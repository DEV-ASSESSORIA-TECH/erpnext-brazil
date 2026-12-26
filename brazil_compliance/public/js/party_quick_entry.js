// Dialog to create a Customer or Supplier: identification and tax registration, then the address in its
// own dialog. The accounting fields stay in the form. Frappe looks for the class by the DocType name.
frappe.provide("brazil_compliance");

class BrazilPartyQuickEntryForm extends frappe.ui.form.QuickEntryForm {
	constructor(...args) {
		super(...args);
		this.skip_redirect_on_error = true;
		this.hide_full_form_button = true;
	}

	get prefix() {
		return this.doctype.toLowerCase();
	}

	set_meta_and_mandatory_fields() {
		super.set_meta_and_mandatory_fields();
		// Customer has no country: this one decides the validations until it has an address.
		this.doc.country ||= frappe.sys_defaults.country;
		this.original_name = this.doc.name;
		const type = `${this.prefix}_type`;
		const brazil = "doc.country == 'Brazil'";
		const company = `${brazil} && doc.${type} != 'Individual'`;
		this.docfields = brazil_compliance.get_quick_entry_fields(this, [
			{ fieldname: type },
			{ fieldtype: "Column Break" },
			{ fieldname: "country", fieldtype: "Link", options: "Country", label: __("Country"), reqd: 1 },
			{ fieldtype: "Section Break", hide_border: 1 },
			{
				fieldname: "tax_id",
				label: __("Tax ID"),
				description: "",
				onchange: () => this.clear_outdated_lookup(),
			},
			{ fieldtype: "Column Break" },
			{
				fieldname: "br_lookup_cnpj",
				fieldtype: "Button",
				label: __("Look Up CNPJ"),
				depends_on: `eval:${company}`,
				hidden: !frappe.boot.br_lookups_enabled,
				click: () => this.lookup_cnpj(),
			},
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "br_registration", fieldtype: "HTML" },
			{ fieldname: `${this.prefix}_name` },
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "br_legal_name", depends_on: `eval:${company}` },
			{ fieldname: "br_state_registration", depends_on: `eval:${company}` },
			{ fieldname: "br_fiscal_email", depends_on: `eval:${company}` },
			// The contact fields of the DocType are read only: ERPNext creates the contact from these values.
			{
				fieldname: "email_address",
				fieldtype: "Data",
				options: "Email",
				label: __("Email"),
				depends_on: `eval:!(${company})`,
			},
			{ fieldtype: "Column Break" },
			{ fieldname: "br_trade_name", depends_on: `eval:${company}` },
			{ fieldname: "br_taxpayer_indicator", depends_on: `eval:${company}` },
			{ fieldname: "mobile_number", fieldtype: "Data", options: "Phone", label: __("Phone") },
		]);
	}

	render_dialog() {
		super.render_dialog();
		this.$wrapper.addClass("br-dialog");
		brazil_compliance.align_button(this, "br_lookup_cnpj");
		this.set_secondary_action(() => this.hide());
		this.set_secondary_action_label(__("Cancel"));
		brazil_compliance.mask_tax_id_input(this.fields_dict.tax_id?.$input, () => {
			if (this.doc.country !== "Brazil") return null;
			return this.is_individual() ? brazil_compliance.mask_cpf : brazil_compliance.mask_cnpj;
		});
		this.onhide = () => {
			frappe.quick_entry = null;
			brazil_compliance.clear_quick_entry_fields(this, this.original_name);
			this.open_address?.();
		};
	}

	is_brazilian_company() {
		return this.doc.country === "Brazil" && !this.is_individual();
	}

	is_individual() {
		return this.doc[`${this.prefix}_type`] === "Individual";
	}

	async lookup_cnpj() {
		const tax_id = this.get_value("tax_id");
		if (!tax_id) {
			frappe.msgprint(__("Fill in the CNPJ in {0} first", [__("Tax ID").bold()]));
			return;
		}
		const response = await frappe
			.call({
				method: "brazil_compliance.lookups.cnpj.lookup_cnpj",
				args: { cnpj: tax_id, doctype: this.doctype },
				freeze: true,
				freeze_message: __("Looking up CNPJ..."),
			})
			.catch(() => null);
		const result = response?.message;
		if (!result || !this.display || this.get_value("tax_id") !== tax_id) return;

		// Often the accountant's email, so the user types the right one.
		const { br_fiscal_email: _email, ...values } = result.values;
		values[`${this.prefix}_name`] = result.name;
		await this.clear_lookup();
		// What the user typed stays.
		const found = Object.fromEntries(
			Object.entries(values).filter(([field]) => !this.fields_dict[field] || !this.get_value(field))
		);
		this.lookup = { tax_id: brazil_compliance.normalize_tax_id(tax_id), result, values: found };
		const shown = Object.fromEntries(Object.entries(found).filter(([field]) => this.fields_dict[field]));
		await this.set_values(shown);
		// The rest is saved with the record without being shown; only a CNPJ with a problem gets a notice.
		if (!result.active) {
			this.get_field("br_registration").$wrapper.html(brazil_compliance.get_status_pill(result));
		}
	}

	clear_outdated_lookup() {
		const tax_id = brazil_compliance.normalize_tax_id(this.get_value("tax_id"));
		if (this.lookup && this.lookup.tax_id !== tax_id) return this.clear_lookup();
	}

	// Remove what the last lookup filled in and the user did not change.
	async clear_lookup() {
		const { values = {} } = this.lookup || {};
		this.lookup = null;
		this.get_field("br_registration").$wrapper.empty();
		const unchanged = Object.keys(values).filter(
			(field) => this.fields_dict[field] && this.get_value(field) === values[field]
		);
		await this.set_values(Object.fromEntries(unchanged.map((field) => [field, ""])));
	}

	update_doc(...args) {
		const doc = super.update_doc(...args);
		doc.__br_address_is_next = frappe.model.can_create("Address") ? 1 : 0;
		doc.mobile_no = doc.mobile_number;
		doc.email_id = doc.email_address;
		const company = this.is_brazilian_company();
		if (company) {
			doc.email_id = "";
		} else {
			// Typed before the type or the country changed.
			for (const field of [
				"br_legal_name",
				"br_trade_name",
				"br_state_registration",
				"br_taxpayer_indicator",
				"br_fiscal_email",
			]) {
				doc[field] = "";
			}
		}
		const { result, values } = (company && this.lookup) || {};
		const not_shown = Object.entries(result?.values || {}).filter(
			([field]) => field in values && !this.fields_dict[field]
		);
		// The same document is sent again after an error, maybe without the lookup.
		for (const field of this.lookup_fields || []) delete doc[field];
		Object.assign(doc, Object.fromEntries(not_shown));
		if (result) Object.assign(doc, { br_lookup_source: result.source, br_lookup_date: result.date });
		this.lookup_fields = [...not_shown.map(([field]) => field), "br_lookup_source", "br_lookup_date"];
		return doc;
	}

	process_after_insert(r) {
		if (!frappe.model.can_create("Address")) {
			super.process_after_insert(r);
			return;
		}
		const { country } = this.doc;
		// The same condition as the rest of the lookup.
		const result = this.is_brazilian_company() ? this.lookup?.result : null;
		frappe.model.clear_doc(this.doctype, this.doc.name);
		this.doc = r.message;
		// The form or field that receives the record waits for the address: a sales order reads it.
		const finish = () => super.process_after_insert(r);
		this.open_address = () =>
			brazil_compliance.new_address(this.doc, { result, country, on_close: finish, is_next: true });
	}
}

frappe.ui.form.CustomerQuickEntryForm = class extends BrazilPartyQuickEntryForm {};
frappe.ui.form.SupplierQuickEntryForm = class extends BrazilPartyQuickEntryForm {};
