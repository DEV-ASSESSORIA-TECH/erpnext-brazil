frappe.query_reports["BR PGDAS-D Revenue"] = {
	filters: erpnext_brazil.simples.get_report_filters(),
	formatter(value, row, column, data, default_formatter) {
		const text = default_formatter(value, row, column, data);
		if (!data?.bold) return text;
		return column.fieldname === "public_administration" ? "" : `<b>${text}</b>`;
	},
};
