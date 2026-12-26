frappe.query_reports["BR PGDAS-D Revenue"] = {
	filters: brazil_compliance.simples.get_report_filters(),
	formatter(value, row, column, data, default_formatter) {
		const text = default_formatter(value, row, column, data);
		return data?.bold ? `<b>${text}</b>` : text;
	},
};
