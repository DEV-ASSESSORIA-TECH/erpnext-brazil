// CNPJ lookup of Company, Customer and Supplier. Each of these forms loads this file.
frappe.provide("erpnext_brazil");

erpnext_brazil.toggle_cnpj_lookup = function (frm) {
	const label = __("Look Up CNPJ");
	frm.remove_custom_button(label);
	// Customer has no country.
	const in_brazil = frm.doctype === "Customer" || frm.doc.country === "Brazil";
	if (!frappe.boot.br_lookups_enabled || !in_brazil || !frm.perm[0]?.write) return;
	frm.add_custom_button(label, () => erpnext_brazil.lookup_cnpj(frm));
};

erpnext_brazil.lookup_cnpj = async function (frm) {
	const tax_id = frm.doc.tax_id;
	if (!tax_id) {
		frappe.msgprint(__("Fill in the CNPJ in {0} first", [__("Tax ID").bold()]));
		return;
	}
	const result = await erpnext_brazil.run_lookup(frm, {
		method: "erpnext_brazil.lookups.cnpj.lookup_cnpj",
		args: { cnpj: tax_id, doctype: frm.doctype },
		field: "tax_id",
		message: __("Looking up CNPJ..."),
	});
	if (!result) return;

	const option = (value) => (value === null ? __("Not informed") : value ? __("Yes") : __("No"));
	const has_address = Object.keys(result.address).length > 0;
	const intro = [
		`<p><span class="indicator-pill ${result.active ? "green" : "red"}">
			${__("Registration status: {0}", [frappe.utils.escape_html(result.status)])}
		</span></p>`,
		`<p>${__("Simples Nacional: {0}. MEI: {1}.", [option(result.simples), option(result.mei)])}</p>`,
	];
	if (has_address && frm.is_new()) {
		intro.push(`<p class="text-muted">${__("Save the form to create the address found.")}</p>`);
	}
	erpnext_brazil.show_lookup_result(frm, {
		title: __("Registration of CNPJ {0}", [frappe.utils.escape_html(tax_id)]),
		result,
		intro: intro.join(""),
		rows: [
			{ label: __("Legal Name"), fields: ["br_legal_name"] },
			{ label: __("Trade Name"), fields: ["br_trade_name"] },
			{ label: __("Main CNAE"), fields: ["br_main_cnae"] },
			{ label: __("Secondary CNAEs"), fields: ["br_secondary_cnaes"] },
			{ label: __("IBGE Municipality Code"), fields: ["br_ibge_municipality_code"] },
			// Often the accountant's email, so the user decides.
			{
				label: __("Email"),
				fields: [frm.doctype === "Company" ? "email" : "br_fiscal_email"],
				optional: true,
			},
		],
		secondary_action: has_address &&
			!frm.is_new() &&
			frappe.model.can_create("Address") && {
				label: __("Create Address"),
				action: () => erpnext_brazil.open_found_address(frm, result),
			},
	});
};

// Open the found address in the full form for review; the quick entry would hide most of its fields.
erpnext_brazil.open_found_address = async function (frm, result) {
	const { doctype, name } = frm.doc;
	await frappe.model.with_doctype("Address");
	const address = frappe.model.get_new_doc("Address");
	Object.assign(address, {
		address_title: name,
		address_type: "Billing",
		...result.address,
		br_lookup_source: result.source,
		br_lookup_date: result.date,
	});
	Object.assign(frappe.model.add_child(address, "links"), { link_doctype: doctype, link_name: name });
	frappe.set_route("Form", "Address", address.name);
};

for (const doctype of ["Company", "Customer", "Supplier"]) {
	frappe.ui.form.on(doctype, {
		refresh: erpnext_brazil.toggle_cnpj_lookup,
		country: erpnext_brazil.toggle_cnpj_lookup,
	});
}
