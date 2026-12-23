const POLL_MILLISECONDS = 5000;
const ROWS_PER_PAGE = 10;

const MAX_NAMES = 20;

// Names of municipalities, closed under their number when there are many.
const get_names = function (names) {
	const text = names.map(frappe.utils.escape_html).join(", ");
	if (names.length <= MAX_NAMES) return `<p>${text}</p>`;
	return `<details class="mb-2"><summary style="cursor: pointer">${__("{0} municipalities", [
		names.length,
	])}</summary>${text}</details>`;
};

// What the import did, as HTML.
const get_result = function (doc) {
	if (doc.status === "In Progress") {
		return `<p>${__(
			"Importing in the background. This page is updated when it ends."
		)}</p>`;
	}
	if (doc.status === "Failed") {
		return `<p>${__(
			"The import failed and no rate was changed. Try again; the cause is in the Error Log."
		)}</p>`;
	}
	if (doc.status !== "Completed" || !doc.result) return "";

	const escape = frappe.utils.escape_html;
	const { missing, all_rejected, reasons, rejected } = JSON.parse(doc.result);
	const parts = [];
	if (missing.length) {
		parts.push(
			`<h5>${__("Municipalities that are not in the file")}</h5>`,
			get_names(missing),
			`<p class="text-muted">${__(
				"Their rates were not changed. Add the rates of the services you use by hand."
			)}</p>`
		);
	}
	if (all_rejected.length) {
		parts.push(
			`<h5>${__("Municipalities with every row rejected")}</h5>`,
			get_names(all_rejected),
			`<p class="text-muted">${__("The rates they had were kept.")}</p>`
		);
	}
	if (rejected) {
		parts.push(
			`<h5>${__("Rejected Rows")}</h5>`,
			`<ul>${Object.entries(reasons)
				.map(([reason, count]) => `<li>${escape(reason)}: ${count}</li>`)
				.join("")}</ul>`,
			`<div class="br-rejections"></div>`
		);
	}
	return parts.join("");
};

// The rejected rows, a page at a time.
const show_rejections = function (wrapper, { rejections, rejected }, page = 0) {
	const escape = (value) => frappe.utils.escape_html(String(value));
	const labels = [__("Line"), __("Municipality"), __("Service"), __("Reason")];
	const start = page * ROWS_PER_PAGE;
	const rows = rejections.slice(start, start + ROWS_PER_PAGE);
	wrapper.html(`<table class="table table-bordered table-condensed">
		<thead><tr>${labels.map((label) => `<th>${label}</th>`).join("")}</tr></thead>
		<tbody>${rows
			.map(
				(row) =>
					`<tr>${[row.line, row.municipality, row.service, row.reason]
						.map((value) => `<td>${escape(value)}</td>`)
						.join("")}</tr>`
			)
			.join("")}</tbody></table>`);
	if (rejections.length > ROWS_PER_PAGE) {
		const button = (label, target) =>
			$(`<button type="button" class="btn btn-default btn-sm">${label}</button>`)
				.prop("disabled", target < 0 || target * ROWS_PER_PAGE >= rejections.length)
				.on("click", () => show_rejections(wrapper, { rejections, rejected }, target));
		const range = __("{0} to {1} of {2}", [start + 1, start + rows.length, rejections.length]);
		$(`<div class="flex align-center justify-between"><span class="text-muted">${range}</span></div>`)
			.append($(`<div class="flex" style="gap: 8px"></div>`).append(button(__("Previous"), page - 1), button(__("Next"), page + 1)))
			.appendTo(wrapper);
	}
	if (rejected > rejections.length) {
		wrapper.append(
			`<p class="text-muted mt-2">${__("Only the first {0} rows are shown.", [rejections.length])}</p>`
		);
	}
};

frappe.ui.form.on("BR ISS Rate Import", {
	setup(frm) {
		frm.set_query("municipalities", () => ({ filters: { state: frm.doc.state } }));
	},

	refresh(frm) {
		if (frm.is_new()) {
			// Opened by its address: the import is created in the dialog.
			frappe.set_route("List", frm.doctype).then(() => frappe.new_doc(frm.doctype));
			return;
		}
		// An import that did not finish starts again from here.
		const can_start = ["Pending", "Failed"].includes(frm.doc.status);
		frm.disable_save(can_start);
		if (can_start) {
			frm.page.set_primary_action(__("Import"), () => frm.trigger("start_import"));
		}
		if (frm.doc.status === "In Progress") {
			// If the queue lost the job, the server lets it start again.
			frm.add_custom_button(__("Try Again"), () => frm.trigger("start_import"));
			frm.trigger("wait_for_result");
		}
		// What is suggested matters only while the municipalities can still be chosen.
		if (!can_start) frm.set_df_property("municipalities", "description", "");
		const wrapper = frm.get_field("result_html").$wrapper.html(get_result(frm.doc));
		const rejections = wrapper.find(".br-rejections");
		if (rejections.length) show_rejections(rejections, JSON.parse(frm.doc.result));
	},

	wait_for_result(frm) {
		const { name } = frm.doc;
		clearTimeout(frm.br_poll);
		frm.br_poll = setTimeout(async () => {
			if (!erpnext_brazil.is_open(frm, name)) return;
			// Asks again after a failure of the network.
			const response = await frappe.db.get_value(frm.doctype, name, "status").catch(() => null);
			if (!erpnext_brazil.is_open(frm, name) || frm.doc.status !== "In Progress") return;
			const status = response?.message?.status;
			if (status && status !== "In Progress") frm.reload_doc();
			else frm.trigger("wait_for_result");
		}, POLL_MILLISECONDS);
	},

	// Another file can be of another state: its municipalities replace the ones chosen.
	async file(frm) {
		await frm.set_value({ state: "", municipalities: [], all_municipalities: 0 });
		const file = frm.doc.file;
		if (!file) return;
		const { message } = await frappe.call({
			method: "erpnext_brazil.brazil.doctype.br_iss_rate_import.br_iss_rate_import.read_file",
			args: { file_url: file },
			freeze: true,
			freeze_message: __("Reading the file"),
		});
		if (!message || frm.doc.file !== file) return;
		message.municipalities.forEach(({ name, municipality_name }) =>
			frappe.utils.add_link_title("BR Municipality", name, municipality_name)
		);
		await frm.set_value("state", message.state);
		await frm.set_value(
			"municipalities",
			message.municipalities.map(({ name }) => ({ municipality: name }))
		);
	},

	async start_import(frm) {
		if (frm.is_dirty()) await frm.save();
		await frm.call({ doc: frm.doc, method: "start", freeze: true, freeze_message: __("Importing") });
		await frm.reload_doc();
	},
});
