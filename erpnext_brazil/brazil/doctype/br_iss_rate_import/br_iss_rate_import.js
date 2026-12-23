const POLL_MILLISECONDS = 5000;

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
	const { missing, all_rejected, reasons, rejections, rejected } = JSON.parse(doc.result);
	const parts = [];
	if (missing.length) {
		parts.push(
			`<h5>${__("Municipalities that are not in the file")}</h5>`,
			`<p>${missing.map(escape).join(", ")}</p>`,
			`<p class="text-muted">${__(
				"Their rates were not changed. Add the rates of the services you use by hand."
			)}</p>`
		);
	}
	if (all_rejected.length) {
		parts.push(
			`<h5>${__("Municipalities with every row rejected")}</h5>`,
			`<p>${all_rejected.map(escape).join(", ")}</p>`,
			`<p class="text-muted">${__("The rates they had were kept.")}</p>`
		);
	}
	if (rejected) {
		parts.push(
			`<h5>${__("Rejected Rows")}</h5>`,
			`<ul>${Object.entries(reasons)
				.map(([reason, count]) => `<li>${escape(reason)}: ${count}</li>`)
				.join("")}</ul>`,
			`<table class="table table-bordered table-condensed"><thead><tr>${[
				__("Line"),
				__("Municipality"),
				__("Service"),
				__("Reason"),
			]
				.map((label) => `<th>${label}</th>`)
				.join("")}</tr></thead><tbody>${rejections
				.map(
					(row) =>
						`<tr>${[row.line, row.municipality, row.service, row.reason]
							.map((value) => `<td>${escape(String(value))}</td>`)
							.join("")}</tr>`
				)
				.join("")}</tbody></table>`
		);
		if (rejected > rejections.length) {
			parts.push(`<p class="text-muted">${__("Only the first {0} rows are shown.", [rejections.length])}</p>`);
		}
	}
	return parts.join("");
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
		frm.get_field("result_html").$wrapper.html(get_result(frm.doc));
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
