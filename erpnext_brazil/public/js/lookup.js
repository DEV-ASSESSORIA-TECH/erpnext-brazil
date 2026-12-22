frappe.provide("erpnext_brazil");

// Show what a lookup found next to the current values and apply only what the user selects.
// `rows` is a list of { label, fields }: the fields of a row are applied together, and those the
// provider did not return are cleared, so that a row never mixes two records.
erpnext_brazil.show_lookup_result = function (frm, { title, result, rows }) {
	const text = (value) => String(value ?? "").trim();
	const same = (a, b) => text(a).localeCompare(text(b), "pt-BR", { sensitivity: "base" }) === 0;
	const join = (values) => values.map(text).filter(Boolean).join(" - ");

	const changes = rows
		.filter((row) =>
			row.fields.some(
				(field) => result.values[field] && text(frm.doc[field]) !== text(result.values[field])
			)
		)
		.map((row) => ({
			...row,
			current: join(row.fields.map((field) => frm.doc[field])),
			found: join(row.fields.map((field) => result.values[field])),
			// Filled values are replaced only when the user asks for it.
			selected: row.fields.every(
				(field) => !text(frm.doc[field]) || same(frm.doc[field], result.values[field])
			),
		}));
	if (!changes.length) {
		frappe.show_alert({ message: __("The form already has the data found"), indicator: "green" });
		return;
	}

	const escape = frappe.utils.escape_html;
	// Closed dialogs stay in the page: the ids must be unique for the labels to work.
	const id = frappe.dom.get_unique_id();
	const body = changes
		.map(
			(row, index) => `<tr>
				<td><input type="checkbox" id="${id}-${index}" data-index="${index}" ${
					row.selected ? "checked" : ""
				}></td>
				<td><label for="${id}-${index}" class="mb-0">${escape(row.label)}</label></td>
				<td class="text-muted">${escape(row.current)}</td>
				<td>${escape(row.found)}</td>
			</tr>`
		)
		.join("");
	const source = __("Source: {0}, {1}", [
		escape(result.source),
		frappe.datetime.str_to_user(result.date),
	]);
	const dialog = new frappe.ui.Dialog({
		title,
		size: "large",
		fields: [
			{
				fieldtype: "HTML",
				fieldname: "changes",
				options: `<table class="table table-bordered">
					<thead><tr>
						<th></th>
						<th>${__("Field")}</th>
						<th>${__("Current Value")}</th>
						<th>${__("Value Found")}</th>
					</tr></thead>
					<tbody>${body}</tbody>
				</table>
				<p class="text-muted small">${source}</p>`,
			},
		],
		primary_action_label: __("Apply Selected"),
		primary_action: async () => {
			const values = {};
			dialog.$wrapper.find("input[data-index]:checked").each((_, input) => {
				for (const field of changes[input.dataset.index].fields) {
					values[field] = result.values[field] ?? "";
				}
			});
			dialog.hide();
			if (!Object.keys(values).length) return;
			await frm.set_value({
				...values,
				br_lookup_source: result.source,
				br_lookup_date: result.date,
			});
		},
	});
	dialog.show();
};
