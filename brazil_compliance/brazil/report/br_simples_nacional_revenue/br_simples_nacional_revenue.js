frappe.query_reports["BR Simples Nacional Revenue"] = {
	filters: [
		...brazil_compliance.simples.get_report_filters(),
		{
			fieldname: "annex",
			label: __("Annex"),
			fieldtype: "Select",
			options: ["Anexo I", "Anexo III", "Anexo IV", "Anexo V"],
			default: "Anexo III",
			reqd: 1,
		},
	],
	onload(report) {
		if (!frappe.model.can_create("BR Simples Nacional Month")) return;
		report.page.add_inner_button(__("Fill In Previous Months"), () => {
			const { company, month, year } = report.get_values();
			const last = brazil_compliance.simples.get_first_day(month, year);
			brazil_compliance.simples.fill_previous_months(company, () => report.refresh(), {
				month: last,
				// The first of the 12 months shown uses the 12 or, from 2027, 13 before it.
				count: last < "2027-12-01" ? 23 : 24,
			});
		});
	},
};
