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
		}
		frm.get_field("result_html").$wrapper.html(erpnext_brazil.get_iss_import_result(frm.doc));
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
