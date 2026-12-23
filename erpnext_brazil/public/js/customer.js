// Only head offices with the CNPJ root of this customer, stored with or without separators.
frappe.ui.form.on("Customer", {
	setup(frm) {
		frm.set_query("br_head_office", () => {
			const root = (frm.doc.tax_id || "").replace(/[\s./-]/g, "").slice(0, 8);
			return {
				filters: {
					name: ["!=", frm.doc.name],
					br_establishment_type: "Matriz",
					tax_id: ["like", ["", ...root, ""].join("%")],
				},
			};
		});
	},
});
