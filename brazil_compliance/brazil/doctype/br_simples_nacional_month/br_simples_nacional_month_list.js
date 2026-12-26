frappe.listview_settings["BR Simples Nacional Month"] = {
	hide_name_column: true,
	onload(listview) {
		if (frappe.model.can_create(listview.doctype)) {
			listview.page.add_inner_button(__("Fill In Previous Months"), () =>
				brazil_compliance.simples.fill_previous_months(null, () => listview.refresh())
			);
		}
	},
};
