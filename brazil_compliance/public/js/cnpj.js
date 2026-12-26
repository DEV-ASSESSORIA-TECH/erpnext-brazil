// CNPJ lookup in the forms of Company, Customer and Supplier.
frappe.provide("brazil_compliance");

// They describe one CNPJ and are cleared when it changes. The server does the same for the API.
brazil_compliance.CNPJ_FIELDS = [
	"br_lookup_source",
	"br_lookup_date",
	"br_establishment_type",
	"br_head_office",
	"br_opening_date",
	"br_registration_status",
	"br_registration_status_date",
];

brazil_compliance.toggle_cnpj_lookup = function (frm) {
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
	frm.add_custom_button(label, () => brazil_compliance.lookup_cnpj(frm));
};

brazil_compliance.get_status_pill = (result) =>
	`<p><span class="indicator-pill ${result.active ? "green" : "red"}">
		${__("Registration status: {0}", [frappe.utils.escape_html(result.status)])}
	</span></p>`;

// Status and Simples Nacional option of the CNPJ found, as HTML.
brazil_compliance.get_registration_status = function (result) {
	const option = (value) => (value === null ? __("Not informed") : value ? __("Yes") : __("No"));
	return `${brazil_compliance.get_status_pill(result)}
		<p>${__("Simples Nacional: {0}. MEI: {1}.", [option(result.simples), option(result.mei)])}</p>`;
};

brazil_compliance.lookup_cnpj = async function (frm) {
	const tax_id = frm.doc.tax_id;
	if (!tax_id) {
		frappe.msgprint(__("Fill in the CNPJ in {0} first", [__("Tax ID").bold()]));
		return;
	}
	const result = await brazil_compliance.run_lookup(frm, {
		method: "brazil_compliance.lookups.cnpj.lookup_cnpj",
		args: { cnpj: tax_id, doctype: frm.doctype },
		field: "tax_id",
		message: __("Looking up CNPJ..."),
	});
	if (!result) return;

	const has_address = Object.keys(result.address).length > 0;
	const intro = [brazil_compliance.get_registration_status(result)];
	// The address is linked to the saved record, so its CNPJ must be the one looked up.
	const saved = !frm.is_new() && !frm.is_dirty();
	const is_company = frm.doctype === "Company";
	// Offered by cnpj_form.js after the first save.
	frm.br_found_address =
		frm.is_new() && has_address ? { tax_id: brazil_compliance.normalize_tax_id(tax_id), result } : null;
	if (has_address && !saved) {
		const hint = frm.is_new()
			? __("The address found opens for review after you save.")
			: __("Save the form to create the address found.");
		intro.push(`<p class="text-muted">${hint}</p>`);
	}
	if (is_company && frm.is_new() && !frm.doc.company_name) {
		result.values.company_name = result.name;
	}
	brazil_compliance.show_lookup_result(frm, {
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
		validate: (values) => brazil_compliance.check_selected_cnaes(frm, values),
		secondary_action: has_address &&
			saved &&
			frappe.model.can_create("Address") && {
				label: __("Create Address"),
				action: () => brazil_compliance.new_address(frm.doc, { result }),
			},
	});
};

// Applying only one of the CNAE rows may leave a code as both main and secondary, which cannot be saved.
brazil_compliance.check_selected_cnaes = function (frm, values) {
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
brazil_compliance.is_open = (frm, name) => {
	const [view, doctype, docname] = frappe.get_route();
	return view === "Form" && doctype === frm.doctype && docname === name && frm.doc.name === name;
};
