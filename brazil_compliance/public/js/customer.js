// Only head offices with the CNPJ root of this customer.
frappe.ui.form.on("Customer", {
	setup(frm) {
		frm.set_query("br_head_office", () => ({
			query: "brazil_compliance.validators.cnpj_registration.search_head_offices",
			filters: { tax_id: frm.doc.tax_id, customer: frm.doc.name },
		}));
	},
});
