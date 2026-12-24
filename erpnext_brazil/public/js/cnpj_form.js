// Forms of Company, Customer and Supplier: CNPJ lookup, collapsed secondary CNAEs, and the address in a
// dialog, after the first save and from the list of addresses.
for (const doctype of ["Company", "Customer", "Supplier"]) {
	frappe.ui.form.on(doctype, {
		refresh(frm) {
			frm.br_tax_id = erpnext_brazil.normalize_tax_id(frm.doc.tax_id);
			erpnext_brazil.toggle_cnpj_lookup(frm);
			erpnext_brazil.show_secondary_cnaes(frm);
			erpnext_brazil.add_address_edit_buttons(frm);
		},
		country: erpnext_brazil.toggle_cnpj_lookup,
		br_secondary_cnaes: erpnext_brazil.show_secondary_cnaes,
		tax_id(frm) {
			const tax_id = erpnext_brazil.normalize_tax_id(frm.doc.tax_id);
			if (tax_id === frm.br_tax_id) return;
			frm.br_tax_id = tax_id;
			const filled = erpnext_brazil.CNPJ_FIELDS.filter((field) => frm.doc[field]);
			if (filled.length) frm.set_value(Object.fromEntries(filled.map((field) => [field, ""])));
		},
		before_save(frm) {
			frm.br_first_save = frm.is_new();
			frm.doc.__br_address_is_next = frm.is_new() && frappe.model.can_create("Address") ? 1 : 0;
		},
		after_save(frm) {
			// Also triggered by some failed saves; the address then waits for the next one.
			if (frm.is_new() || !frm.br_first_save) return;
			frm.br_first_save = false;
			const found = frm.br_found_address;
			frm.br_found_address = null;
			if (frm.doctype === "Company" && frm.doc.country !== "Brazil") return;
			// A customer created from a lead receives the addresses of the lead.
			if (!frappe.model.can_create("Address") || frm.doc.__onload?.addr_list?.length) return;
			const same = found?.tax_id === erpnext_brazil.normalize_tax_id(frm.doc.tax_id);
			const { name } = frm.doc;
			// The form is still loading what it shows for a saved record.
			const open = () =>
				erpnext_brazil.is_open(frm, name) &&
				erpnext_brazil.new_address(frm.doc, {
					result: same ? found.result : null,
					country: frm.doctype === "Customer" ? null : frm.doc.country,
					is_next: true,
				});
			setTimeout(() => frappe.after_ajax(open), 300);
		},
	});
}
