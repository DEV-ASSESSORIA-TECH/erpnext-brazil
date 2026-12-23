// The page, not the file: the name of the file has its date and changes at each update.
const OFFICIAL_PAGE = "https://www.gov.br/nfse/pt-br/biblioteca/aliquotas";

frappe.ui.form.on("BR ISS Rate Import", {
	setup(frm) {
		frm.set_query("municipalities", () => ({ filters: { state: frm.doc.state } }));
	},

	refresh(frm) {
		const link = `<a href="${OFFICIAL_PAGE}" target="_blank" rel="noopener noreferrer">${__(
			"ISS rates page of the NFS-e portal"
		)}</a>`;
		frm.get_field("instructions").$wrapper.html(
			`<p class="text-muted">${__(
				"Download the ZIP file from the {0}, extract it and upload the CSV of the state.",
				[link]
			)}</p>`
		);
		// The import saves the document: a single button does both.
		const can_start = ["Pending", "Failed"].includes(frm.doc.status);
		frm.disable_save(can_start);
		if (can_start) {
			frm.page.set_primary_action(__("Import"), () => frm.trigger("start_import"));
		}
		frm.trigger("show_result");
	},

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
		if (frm.is_new() || frm.is_dirty()) await frm.save();
		await frm.call({ doc: frm.doc, method: "start", freeze: true, freeze_message: __("Importing") });
		await frm.reload_doc();
	},

	show_result(frm) {
		const wrapper = frm.get_field("result_html").$wrapper.empty();
		if (frm.doc.status === "In Progress") {
			wrapper.html(`<p>${__("Importing in the background. This page is updated when it ends.")}</p>`);
			// If the queue lost the job, the server lets it start again.
			frm.add_custom_button(__("Try Again"), () => frm.trigger("start_import"));
		} else if (frm.doc.status === "Failed") {
			wrapper.html(
				`<p>${__("The import failed and no rate was changed. Try again; the cause is in the Error Log.")}</p>`
			);
		}
		if (frm.doc.status !== "Completed" || !frm.doc.result) return;

		const escape = frappe.utils.escape_html;
		const { missing, all_rejected, reasons, rejections, rejected } = JSON.parse(frm.doc.result);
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
		wrapper.html(parts.join(""));
	},
});
