// Secondary CNAEs: up to 99 long names, shown only when the user asks for them.
frappe.provide("erpnext_brazil");

// `titles` in a closed list. `label` is HTML.
erpnext_brazil.get_collapsed_list = (label, titles) =>
	`<details><summary style="cursor: pointer">${label}</summary>${titles
		.map(frappe.utils.escape_html)
		.join("<br>")}</details>`;

// The number of CNAEs in the title of their collapsed section.
erpnext_brazil.show_secondary_cnae_count = function (frm) {
	const { head, indicator } = frm.fields_dict.br_secondary_cnaes_section || {};
	if (!head) return;
	head.find(".br-count").remove();
	const count = (frm.doc.br_secondary_cnaes || []).length;
	if (count) $(`<span class="br-count text-muted">· ${count}</span>`).insertBefore(indicator);
};
