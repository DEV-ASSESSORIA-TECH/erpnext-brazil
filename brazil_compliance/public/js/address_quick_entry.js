// Dialog to create and edit an Address, in the order of a Brazilian address: the CEP comes first and
// fills the rest. Frappe looks for the quick entry class of a DocType by its name.
frappe.provide("brazil_compliance");

const IN_BRAZIL = "eval:doc.country == 'Brazil'";
const PARTIES = ["Company", "Customer", "Supplier"];

frappe.ui.form.AddressQuickEntryForm = class BrazilAddressQuickEntryForm extends (
	frappe.ui.form.AddressQuickEntryForm
) {
	constructor(...args) {
		super(...args);
		// An error keeps the dialog open instead of moving to the full form.
		this.skip_redirect_on_error = true;
		this.hide_full_form_button = true;
	}

	set_meta_and_mandatory_fields() {
		super.set_meta_and_mandatory_fields();
		this.is_new_address = Boolean(this.doc.__islocal);
		if (this.is_new_address) this.doc.country ||= frappe.sys_defaults.country;
		this.br_city = this.get_city();
		this.was_primary = !this.is_new_address && this.doc.is_primary_address;
		this.original_name = this.doc.name;
		this.docfields = brazil_compliance.get_quick_entry_fields(this, [
			{ fieldname: "pincode", label: this.get_postal_code_label() },
			{ fieldtype: "Column Break" },
			{
				fieldname: "br_lookup_cep",
				fieldtype: "Button",
				label: __("Look Up CEP"),
				depends_on: IN_BRAZIL,
				hidden: !frappe.boot.br_lookups_enabled,
				click: () => this.lookup_cep(),
			},
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "address_line1", label: __("Street") },
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "br_address_number" },
			{ fieldname: "br_neighborhood" },
			{ fieldname: "state" },
			{ fieldname: "address_type" },
			{ fieldname: "phone" },
			{ fieldtype: "Column Break" },
			{ fieldname: "address_line2", label: __("Address Complement") },
			{ fieldname: "city", label: __("Municipality") },
			{
				fieldname: "country",
				onchange: () => this.set_df_property("pincode", "label", this.get_postal_code_label()),
			},
			{ fieldname: "address_title" },
			{ fieldname: "email_id" },
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "is_primary_address" },
			{ fieldtype: "Column Break" },
			{ fieldname: "is_shipping_address" },
		]);
	}

	get_postal_code_label() {
		return this.doc.country === "Brazil" ? __("CEP") : __("Postal Code");
	}

	get_title() {
		if (!this.is_new_address) return __("Edit Address");
		return this.title || super.get_title();
	}

	render_dialog() {
		// Runs the callback that sets `source_frm`, when a form opened the dialog.
		super.render_dialog();
		this.$wrapper.addClass("br-dialog");
		brazil_compliance.align_button(this, "br_lookup_cep");
		this.set_secondary_action(() => this.hide());
		this.set_secondary_action_label(__("Cancel"));
		this.onhide = () => {
			frappe.quick_entry = null;
			brazil_compliance.clear_quick_entry_fields(this, this.original_name);
			this.on_close?.();
		};

		const link = (this.doc.links || []).find((row) => PARTIES.includes(row.link_doctype));
		if (this.source_frm && PARTIES.includes(this.source_frm.doctype)) {
			this.party = { doctype: this.source_frm.doctype, name: this.source_frm.doc.name };
			// The first address is the primary one.
			if (this.is_new_address && !this.source_frm.doc.__onload?.addr_list?.length) {
				this.set_values({ is_primary_address: 1, is_shipping_address: 1 });
			}
		} else if (link) {
			this.party = { doctype: link.link_doctype, name: link.link_name };
		}
		if (this.party && this.is_new_address) {
			const title = this.doc.address_title || (this.source_frm ? brazil_compliance.get_party_title(this.source_frm.doc) : link.link_name);
			this.set_value("address_title", title);
			this.set_df_property("address_title", "hidden", 1);
		}
	}

	async lookup_cep() {
		const cep = this.get_value("pincode");
		if (!cep) {
			frappe.msgprint(__("Fill in the CEP in {0} first", [this.get_postal_code_label().bold()]));
			return;
		}
		const response = await frappe
			.call({
				method: "brazil_compliance.lookups.cep.lookup_cep",
				args: { cep },
				freeze: true,
				freeze_message: __("Looking up CEP..."),
			})
			.catch(() => null);
		const result = response?.message;
		if (!result || !this.display || this.get_value("pincode") !== cep) return;
		const { br_ibge_municipality_code, ...values } = result.values;
		// A CEP of a whole municipality has no street: what was typed stays.
		await this.set_values(values);
		this.br_city = this.get_city(values);
		Object.assign(this.doc, {
			br_ibge_municipality_code: br_ibge_municipality_code || "",
			br_lookup_source: result.source,
			br_lookup_date: result.date,
		});
		frappe.show_alert({ message: __("Address filled in from the CEP"), indicator: "green" });
		this.get_field("br_address_number").set_focus();
	}

	get_city({ city, state } = this.doc) {
		return `${city || ""}|${state || ""}`;
	}

	update_doc(...args) {
		const doc = super.update_doc(...args);
		// The code belongs to the city found; the server finds the one of the city typed.
		if (this.get_city(doc) !== this.br_city) doc.br_ibge_municipality_code = "";
		// Saved first and promoted next: an address that the record refuses must not replace the primary one.
		this.make_primary =
			this.returns_to_party() &&
			Boolean(doc.is_primary_address) &&
			!this.was_primary &&
			frappe.model.can_write(this.party.doctype);
		if (this.make_primary) doc.is_primary_address = 0;
		return doc;
	}

	// False when created from a link field, or without a record to go back to.
	returns_to_party() {
		return Boolean(this.party) && !(frappe._from_link && !this.on_close);
	}

	insert(values) {
		const saved = super.insert(values);
		// Not in the document sent, but still chosen in the dialog, if an error keeps it open.
		if (this.make_primary) this.doc.is_primary_address = 1;
		return saved;
	}

	async process_after_insert(r) {
		const { party } = this;
		if (!this.returns_to_party()) {
			super.process_after_insert(r);
			return;
		}
		this.br_saved = true;
		frappe.model.clear_doc("Address", this.doc.name);
		this.doc = r.message;
		if (this.make_primary) {
			// The address is already saved: the framework shows why it could not be the primary one.
			await frappe
				.xcall("brazil_compliance.addresses.set_primary_address", { ...party, address: this.doc.name })
				.catch(() => null);
		}
		if (cur_frm?.doctype === party.doctype && cur_frm.doc.name === party.name) cur_frm.reload_doc();
	}
};

// Fields of a dialog: those in `layout`, with the properties of the DocType, and the ones the site made
// mandatory or added to the quick entry.
brazil_compliance.get_quick_entry_fields = function (dialog, layout) {
	const names = layout.map((field) => field.fieldname).filter(Boolean);
	const fields = layout.map((field) => {
		// The framework takes the properties from the copy of this document whenever it draws the dialog.
		const df =
			field.fieldname && frappe.meta.get_docfield(dialog.doctype, field.fieldname, dialog.doc.name);
		// The new document already has the defaults, which would replace the values it brings.
		return df ? Object.assign(df, { default: null }, field) : field;
	});
	const others = dialog.docfields.filter(
		(df) => !names.includes(df.fieldname) && !["Section Break", "Column Break"].includes(df.fieldtype)
	);
	return others.length ? [...fields, { fieldtype: "Section Break", hide_border: 1 }, ...others] : fields;
};

// The full form of the same document must not get the properties of the dialog.
brazil_compliance.clear_quick_entry_fields = ({ doctype }, name) => {
	delete frappe.meta.docfield_copy[doctype]?.[name];
};

// Put the button at the height of the input next to it, which has a label above.
brazil_compliance.align_button = (dialog, fieldname) =>
	dialog.get_field(fieldname).$wrapper.css("padding-top", "calc(var(--text-base) * 1.5 + 6px)");

brazil_compliance.get_party_title = (party) => party[`${party.doctype.toLowerCase()}_name`] || party.name;

// The warnings of the server for a Customer or Supplier without an address.
function warn_missing_address({ doctype, tax_id, br_state_registration }, country) {
	let message;
	if (doctype === "Customer" && !country && (tax_id || br_state_registration)) {
		message = __("Add an address to validate the Tax ID and the State Registration of this Customer");
	} else if (doctype !== "Company" && (!country || country === "Brazil") && br_state_registration) {
		message = __("Add an address with the state to validate the State Registration");
	}
	if (message) frappe.show_alert({ message, indicator: "orange" });
}

// Open the dialog for the address of `party`, a saved record. `result` is the CNPJ lookup with the address
// to review; without it, only the country is filled in. `on_close` runs when the dialog closes, saved or not.
// `is_next` is for a record that was just created: the server left to this dialog the warning about its address.
brazil_compliance.new_address = async function (party, { result, country, on_close, is_next } = {}) {
	await frappe.model.with_doctype("Address");
	const address = frappe.model.get_new_doc("Address", null, null, true);
	Object.assign(address, {
		address_title: brazil_compliance.get_party_title(party),
		address_type: "Billing",
		country: country || party.country || frappe.sys_defaults.country,
	});
	if (result && Object.keys(result.address).length) {
		Object.assign(address, result.address, {
			br_lookup_source: result.source,
			br_lookup_date: result.date,
		});
	}
	if (!party.__onload?.addr_list?.length) {
		address.is_primary_address = address.is_shipping_address = 1;
	}
	address.links = [{ link_doctype: party.doctype, link_name: party.name }];
	const dialog = await frappe.ui.form.make_quick_entry("Address", null, null, address);
	dialog.set_title(__("Address of {0}", [frappe.utils.escape_html(address.address_title)]));
	dialog.on_close = () => {
		if (is_next && !dialog.br_saved) warn_missing_address(party, country);
		on_close?.();
	};
	return dialog;
};

// A button to edit each address in the dialog, next to the native menu of its card.
brazil_compliance.add_address_edit_buttons = function (frm) {
	if (!frappe.model.can_write("Address")) return;
	$(frm.fields_dict.address_html?.wrapper)
		.find(".address-box")
		.each((_, box) => {
			if ($(box).find(".br-edit-address").length) return;
			$(`<button type="button" class="btn btn-default btn-xs br-edit-address mt-2">${__("Edit")}</button>`)
				.on("click", async () => {
					const address = await frappe.db.get_doc("Address", box.dataset.name);
					frappe.ui.form.make_quick_entry(
						"Address",
						null,
						(dialog) => (dialog.source_frm = frm),
						address
					);
				})
				.appendTo(box);
		});
};
