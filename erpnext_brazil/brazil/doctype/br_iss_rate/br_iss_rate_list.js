frappe.listview_settings["BR ISS Rate"] = {
	onload(listview) {
		if (frappe.model.can_create("BR ISS Rate Import")) {
			listview.page.add_inner_button(__("Import from the NFS-e Portal"), () =>
				frappe.new_doc("BR ISS Rate Import")
			);
		}
	},
};
