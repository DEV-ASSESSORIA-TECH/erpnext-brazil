frappe.query_reports["BR Simples Nacional Revenue"] = {
	filters: [
		...erpnext_brazil.simples.get_report_filters(),
		{
			fieldname: "annex",
			label: __("Annex"),
			fieldtype: "Select",
			options: ["Anexo I", "Anexo III", "Anexo IV", "Anexo V"],
			default: "Anexo III",
			reqd: 1,
		},
	],
};
