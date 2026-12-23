// CNPJ lookup of Company, Customer and Supplier. Each of these forms loads this file.
frappe.provide("erpnext_brazil");

// They describe one CNPJ and are cleared when it changes. The server does the same for the API.
erpnext_brazil.CNPJ_FIELDS = [
	"br_lookup_source",
	"br_lookup_date",
	"br_establishment_type",
	"br_head_office",
	"br_opening_date",
	"br_registration_status",
	"br_registration_status_date",
];

// As the server compares them: only the separators may differ.
erpnext_brazil.normalize_tax_id = (value) => (value || "").replace(/[\s./-]/g, "").toUpperCase();

erpnext_brazil.toggle_cnpj_lookup = function (frm) {
	const label = __("Look Up CNPJ");
	const allowed = frappe.boot.br_lookups_enabled && frm.perm[0]?.write;
	if (frm.doctype === "Company") {
		// The button is a field, next to the tax ID.
		frm.toggle_display("br_lookup_cnpj", Boolean(allowed));
		return;
	}
	frm.remove_custom_button(label);
	// Customer has no country.
	const in_brazil = frm.doctype === "Customer" || frm.doc.country === "Brazil";
	if (!allowed || !in_brazil) return;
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
	// The address is linked to the saved record, so its CNPJ must be the one looked up.
	const saved = !frm.is_new() && !frm.is_dirty();
	const is_company = frm.doctype === "Company";
	const new_company = is_company && frm.is_new();
	// Opened by company.js after the first save.
	frm.br_found_address = new_company && has_address ? { tax_id: erpnext_brazil.normalize_tax_id(tax_id), result } : null;
	if (has_address && !saved) {
		const hint = new_company
			? __("The address found opens for review after you save.")
			: __("Save the form to create the address found.");
		intro.push(`<p class="text-muted">${hint}</p>`);
	}
	if (new_company && !frm.doc.company_name) {
		result.values.company_name = result.values.br_trade_name || result.values.br_legal_name;
	}
	erpnext_brazil.show_lookup_result(frm, {
		title: __("Registration of CNPJ {0}", [frappe.utils.escape_html(tax_id)]),
		result,
		intro: intro.join(""),
		rows: [
			{ label: __("Company Name"), fields: ["company_name"] },
			{ label: __("Legal Name"), fields: ["br_legal_name"] },
			{ label: __("Trade Name"), fields: ["br_trade_name"] },
			{ label: __("Establishment Type"), fields: ["br_establishment_type"] },
			{ label: __("Opening Date"), fields: [is_company ? "date_of_establishment" : "br_opening_date"] },
			{
				label: __("Registration Status"),
				fields: ["br_registration_status", "br_registration_status_date"],
			},
			{ label: __("Main CNAE"), fields: ["br_main_cnae"] },
			{ label: __("Secondary CNAEs"), fields: ["br_secondary_cnaes"] },
			{ label: __("IBGE Municipality Code"), fields: ["br_ibge_municipality_code"] },
			{ label: __("State Registration"), fields: ["br_state_registration"] },
			// Often the accountant's email and phone, so the user decides.
			{
				label: __("Email"),
				fields: [is_company ? "email" : "br_fiscal_email"],
				optional: true,
			},
			{ label: __("Phone"), fields: ["phone_no"], optional: true },
		],
		validate: (values) => erpnext_brazil.check_selected_cnaes(frm, values),
		secondary_action: has_address &&
			saved &&
			frappe.model.can_create("Address") && {
				label: __("Create Address"),
				action: () => erpnext_brazil.open_found_address(frm, result),
			},
	});
};

// Applying only one of the CNAE rows may leave a code as both main and secondary, which cannot be saved.
erpnext_brazil.check_selected_cnaes = function (frm, values) {
	const { br_main_cnae: main, br_secondary_cnaes: secondary } = { ...frm.doc, ...values };
	if (!("br_main_cnae" in values || "br_secondary_cnaes" in values)) return true;
	if (!main || !(secondary || []).some((row) => row.cnae === main)) return true;
	frappe.msgprint(
		__("CNAE {0} would be both main and secondary. Change the selected CNAE rows.", [
			frappe.utils.escape_html(frappe.utils.get_link_title("BR CNAE", main) || main).bold(),
		])
	);
	return false;
};

// Whether the user is still in the form of this record: `frm` is the same for every record of a DocType.
erpnext_brazil.is_open = (frm, name) => {
	const [view, doctype, docname] = frappe.get_route();
	return view === "Form" && doctype === frm.doctype && docname === name && frm.doc.name === name;
};

// Open the found address in the full form for review; the quick entry would hide most of its fields.
erpnext_brazil.open_found_address = async function (frm, result) {
	const { doctype, name } = frm.doc;
	await frappe.model.with_doctype("Address");
	if (!erpnext_brazil.is_open(frm, name)) return;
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
		refresh(frm) {
			frm.br_tax_id = erpnext_brazil.normalize_tax_id(frm.doc.tax_id);
			erpnext_brazil.toggle_cnpj_lookup(frm);
		},
		country: erpnext_brazil.toggle_cnpj_lookup,
		tax_id(frm) {
			const tax_id = erpnext_brazil.normalize_tax_id(frm.doc.tax_id);
			if (tax_id === frm.br_tax_id) return;
			frm.br_tax_id = tax_id;
			const filled = erpnext_brazil.CNPJ_FIELDS.filter((field) => frm.doc[field]);
			if (filled.length) frm.set_value(Object.fromEntries(filled.map((field) => [field, ""])));
		},
	});
}
