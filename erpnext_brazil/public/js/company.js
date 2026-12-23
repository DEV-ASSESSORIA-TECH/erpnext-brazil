// Company in Brazil: currency of a new company, CNPJ typed with its separators, lookup button next to
// the tax ID and, after the first save, the address the lookup found.
frappe.provide("erpnext_brazil");

// 12ABC34501DE35 -> 12.ABC.345/01DE-35, also for a value still being typed. A CPF pasted with its
// separators is kept; one typed without them cannot be told from a CNPJ, and the server formats it.
erpnext_brazil.mask_cnpj = function (value) {
	if (/^\s*\d{3}\.\d{3}\.\d{3}-\d{2}\s*$/.test(value)) return value;
	const characters = erpnext_brazil.normalize_tax_id(value);
	if (characters.length > 14 || /[^0-9A-Z]/.test(characters)) return value;
	const parts = [
		characters.slice(0, 2),
		characters.slice(2, 5),
		characters.slice(5, 8),
		characters.slice(8, 12),
		characters.slice(12),
	];
	return parts.reduce((text, part, index) => (part ? text + ["", ".", ".", "/", "-"][index] + part : text), "");
};

erpnext_brazil.mask_tax_id_input = function (frm) {
	const input = frm.fields_dict.tax_id?.$input;
	if (!input) return;
	input.off("input.br_mask").on("input.br_mask", function () {
		if (frm.doc.country !== "Brazil") return;
		const masked = erpnext_brazil.mask_cnpj(this.value);
		if (masked === this.value) return;
		// Keep the cursor after the same character, whatever the separators before it.
		const typed = erpnext_brazil.normalize_tax_id(this.value.slice(0, this.selectionStart)).length;
		let position = 0;
		for (let count = 0; count < typed && position < masked.length; position++) {
			if (/[0-9A-Z]/.test(masked[position])) count++;
		}
		this.value = masked;
		this.setSelectionRange(position, position);
	});
};

frappe.ui.form.on("Company", {
	refresh(frm) {
		erpnext_brazil.mask_tax_id_input(frm);
		frm.trigger("br_set_currency");
	},
	country: (frm) => frm.trigger("br_set_currency"),
	br_set_currency(frm) {
		if (frm.is_new() && frm.doc.country === "Brazil" && !frm.doc.default_currency) {
			frm.set_value("default_currency", "BRL");
		}
	},
	br_lookup_cnpj: (frm) => erpnext_brazil.lookup_cnpj(frm),
	after_save(frm) {
		// Also triggered by some failed saves; the address then waits for the next one.
		if (frm.is_new()) return;
		const found = frm.br_found_address;
		frm.br_found_address = null;
		if (!found || found.tax_id !== erpnext_brazil.normalize_tax_id(frm.doc.tax_id)) return;
		if (!frappe.model.can_create("Address")) return;
		// ERPNext loads the charts of accounts on refresh and sets them in the form open at that moment.
		const { name } = frm.doc;
		const open = () => erpnext_brazil.is_open(frm, name) && erpnext_brazil.open_found_address(frm, found.result);
		setTimeout(() => frappe.after_ajax(open), 300);
	},
});
