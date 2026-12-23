// Secondary CNAEs: up to 99 long names, shown only when the user asks for them.
frappe.provide("erpnext_brazil");

// `titles` in a closed list. `label` is HTML.
erpnext_brazil.get_collapsed_list = (label, titles) =>
	`<details><summary style="cursor: pointer">${label}</summary>${titles
		.map(frappe.utils.escape_html)
		.join("<br>")}</details>`;

// One line with the number of CNAEs in place of the field, which opens there to be read and edited.
erpnext_brazil.show_secondary_cnaes = function (frm) {
	const field = frm.fields_dict.br_secondary_cnaes;
	if (!field?.$wrapper) return;
	const count = (frm.doc.br_secondary_cnaes || []).length;
	const last = frm.br_cnaes;
	const same = last?.name === frm.doc.name;
	// Another record, or several CNAEs added at once by the lookup. One typed by the user keeps it open.
	const open = same && count - last.count <= 1 ? last.open : false;
	frm.br_cnaes = { name: frm.doc.name, count, open };

	field.$wrapper.find(".br-cnaes-summary").remove();
	field.$wrapper.toggleClass("br-cnaes-closed", Boolean(count) && !open);
	if (!count) {
		// Nothing to hide: the empty field is already one line.
		frm.br_cnaes.open = true;
		return;
	}
	const label = count === 1 ? __("1 CNAE") : __("{0} CNAEs", [count]);
	$(`<div class="br-cnaes-summary"><span>${label}</span>
		<a href="#" aria-expanded="${open}">${open ? __("Hide") : __("View")}</a></div>`)
		.insertBefore(field.$wrapper.find(".control-input-wrapper"))
		.find("a")
		.on("click", (event) => {
			event.preventDefault();
			frm.br_cnaes.open = !open;
			erpnext_brazil.show_secondary_cnaes(frm);
		});
};
