// Only head offices with the CNPJ root of this customer, stored with or without separators.
frappe.ui.form.on("Customer", {
	setup(frm) {
		frm.set_query("br_head_office", () => {
			const root = (frm.doc.tax_id || "").replace(/[\s./-]/g, "").slice(0, 8);
			return {
				filters: {
					name: ["!=", frm.doc.name],
					br_establishment_type: "Matriz",
					tax_id: ["like", `${root.slice(0, 2)}%${root.slice(2, 5)}%${root.slice(5)}%`],
				},
			};
		});
	},
	// They describe the previous CNPJ. The server does the same for the API.
	tax_id(frm) {
		frm.set_value({
			br_establishment_type: "",
			br_head_office: "",
			br_opening_date: "",
			br_registration_status: "",
			br_registration_status_date: "",
		});
	},
});
