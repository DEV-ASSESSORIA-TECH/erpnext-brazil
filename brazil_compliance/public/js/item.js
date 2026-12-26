// The NBS codes related to the chosen service come first; every other code stays available.
frappe.ui.form.on("Item", {
	setup(frm) {
		frm.set_query("br_nbs", () => ({
			query: "brazil_compliance.services.search_nbs",
			filters: { service_item: frm.doc.br_service_code },
		}));
		// Replaces the native "Filtered by", which would be wrong: the item only orders the list.
		frm.set_df_property(
			"br_nbs",
			"filter_description",
			__("Codes related to the service come first. Type to search all of them.")
		);
	},
	// With Tab, the NBS list opens before the LC 116 item is fetched: search again when it arrives.
	br_service_code(frm) {
		const nbs = frm.fields_dict.br_nbs;
		if (nbs.$input?.is(":focus") && !nbs.$input.val()) {
			nbs.on_input();
		}
	},
});
