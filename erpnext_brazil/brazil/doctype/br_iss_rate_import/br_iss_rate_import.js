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

	async start_import(frm) {
		if (frm.is_dirty()) await frm.save();
		await frm.call({ doc: frm.doc, method: "start", freeze: true, freeze_message: __("Importing") });
		await frm.reload_doc();
	},
});
