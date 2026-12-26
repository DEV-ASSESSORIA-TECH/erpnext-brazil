frappe.listview_settings["BR ISS Rate"] = {
	hide_name_column: true,
	// The framework shows a percentage as a progress bar, without the number.
	formatters: { rate: (value) => `${format_number(flt(value), null, 2)}%` },
	onload(listview) {
		if (frappe.model.can_create("BR ISS Rate Import")) {
			listview.page.add_inner_button(__("Import from the NFS-e Portal"), () =>
				frappe.new_doc("BR ISS Rate Import")
			);
		}
	},
};
