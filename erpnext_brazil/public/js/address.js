frappe.ui.form.on("Address", {
	refresh(frm) {
		frm.trigger("br_toggle_cep_lookup");
	},
	country(frm) {
		frm.trigger("br_toggle_cep_lookup");
	},
	br_toggle_cep_lookup(frm) {
		const label = __("Look Up CEP");
		frm.remove_custom_button(label);
		if (!frappe.boot.br_lookups_enabled || frm.doc.country !== "Brazil" || !frm.perm[0]?.write) return;
		frm.add_custom_button(label, () => frm.trigger("br_lookup_cep"));
	},
	async br_lookup_cep(frm) {
		if (!frm.doc.pincode) {
			frappe.msgprint(__("Fill in the CEP in {0} first", [__("Postal Code").bold()]));
			return;
		}
		const { name, pincode } = frm.doc;
		// The framework already shows the error of a failed call.
		const response = await frappe
			.call({
				method: "erpnext_brazil.lookups.cep.lookup_cep",
				args: { cep: pincode },
				freeze: true,
				freeze_message: __("Looking up CEP..."),
			})
			.catch(() => null);
		const result = response?.message;
		// The form may show another document or CEP by the time the answer arrives.
		if (!result || frm.doc.name !== name || frm.doc.pincode !== pincode) return;
		erpnext_brazil.show_lookup_result(frm, {
			title: __("Address of CEP {0}", [pincode]),
			result,
			rows: [
				{ label: __("Address Line 1"), fields: ["address_line1"] },
				{ label: __("Neighborhood"), fields: ["br_neighborhood"] },
				{ label: __("Municipality"), fields: ["city", "state", "br_ibge_municipality_code"] },
			],
		});
	},
});
