// Dialog to add the ISS rate of a service in a municipality by hand.
frappe.ui.form.BRISSRateQuickEntryForm = class extends frappe.ui.form.QuickEntryForm {
	constructor(...args) {
		super(...args);
		this.skip_redirect_on_error = true;
		this.hide_full_form_button = true;
		// The list of municipalities would open over the dialog.
		this.no_focus = true;
	}

	set_meta_and_mandatory_fields() {
		super.set_meta_and_mandatory_fields();
		this.original_name = this.doc.name;
		this.docfields = brazil_compliance.get_quick_entry_fields(this, [
			{ fieldname: "municipality" },
			{ fieldname: "national_service" },
			{ fieldname: "rate" },
			{ fieldtype: "Section Break", hide_border: 1 },
			{ fieldname: "from_date" },
			{ fieldtype: "Column Break" },
			{ fieldname: "to_date" },
		]);
	}

	get_title() {
		return __("Add ISS Rate");
	}

	render_dialog() {
		super.render_dialog();
		this.$wrapper.addClass("br-dialog");
		this.set_secondary_action(() => this.hide());
		this.set_secondary_action_label(__("Cancel"));
		this.onhide = () => {
			frappe.quick_entry = null;
			brazil_compliance.clear_quick_entry_fields(this, this.original_name);
		};
	}

	process_after_insert(r) {
		super.process_after_insert(r);
		if (cur_list?.doctype === this.doctype) cur_list.refresh();
	}
};
