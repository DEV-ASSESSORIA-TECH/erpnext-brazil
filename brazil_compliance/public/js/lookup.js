frappe.provide("brazil_compliance");

// Show what a lookup found next to the current values and apply only what the user selects.
// `rows` is a list of { label, fields, optional }: the fields of a row are applied together, and
// those the provider did not return are cleared, so that a row never mixes two records. An
// `optional` row is never selected in advance. `intro` is HTML shown above the table.
// `validate` receives the selected values and returns false to keep the dialog open.
brazil_compliance.show_lookup_result = function (frm, { title, result, rows, intro, validate, secondary_action }) {
	// The CNAEs are a table: compare and show their codes, whatever their order.
	const text = (value) =>
		Array.isArray(value)
			? value
					.map((row) => row.cnae)
					.sort()
					.join("; ")
			: String(value ?? "").trim();
	const display = (field, value) =>
		value && frm.fields_dict[field]?.df.fieldtype === "Date"
			? frappe.datetime.str_to_user(value)
			: text(value);
	const same = (a, b) => text(a).localeCompare(text(b), "pt-BR", { sensitivity: "base" }) === 0;
	const escape = frappe.utils.escape_html;
	// A list, such as the secondary CNAEs, shows only how many items it has until the user opens it.
	const to_html = (values, label) =>
		values
			.map((value) => {
				if (!Array.isArray(value)) return escape(value);
				return value.length ? brazil_compliance.get_collapsed_list(label(value.length), value) : "";
			})
			.filter(Boolean)
			.join(" - ");
	const current_label = (field) => {
		const value = frm.doc[field];
		const title_of = (code) => frappe.utils.get_link_title("BR CNAE", code) || code;
		if (Array.isArray(value)) return value.map((row) => title_of(row.cnae));
		return field === "br_main_cnae" ? text(title_of(value)) : display(field, value);
	};

	const changes = rows
		.filter((row) =>
			row.fields.some(
				(field) => result.values[field] && text(frm.doc[field]) !== text(result.values[field])
			)
		)
		.map((row) => ({
			...row,
			current: to_html(row.fields.map(current_label), (count) => (count === 1 ? __("1 filled in") : __("{0} filled in", [count]))),
			found: to_html(
				row.fields.map((field) => result.labels?.[field] || display(field, result.values[field])),
				(count) => {
					const current = row.fields.reduce(
						(total, field) => total + (Array.isArray(frm.doc[field]) ? frm.doc[field].length : 0),
						0
					);
					const label = count === 1 ? __("1 found") : __("{0} found", [count]);
					return current ? `${label}, ${__("replacing the current {0}", [current])}` : label;
				}
			),
			// Filled values are replaced only when the user asks for it.
			selected:
				!row.optional &&
				row.fields.every(
					(field) => !text(frm.doc[field]) || same(frm.doc[field], result.values[field])
				),
		}));
	const up_to_date = __("The form already has the data found");
	if (!changes.length && !intro) {
		frappe.show_alert({ message: up_to_date, indicator: "green" });
		return;
	}

	// Closed dialogs stay in the page: the ids must be unique for the labels to work.
	const id = frappe.dom.get_unique_id();
	const body = changes
		.map(
			(row, index) => `<tr>
				<td><input type="checkbox" id="${id}-${index}" data-index="${index}" ${
				row.selected ? "checked" : ""
			}></td>
				<td><label for="${id}-${index}" class="mb-0">${escape(row.label)}</label></td>
				<td class="text-muted">${row.current}</td>
				<td>${row.found}</td>
			</tr>`
		)
		.join("");
	const table = `<table class="table table-bordered">
		<thead><tr>
			<th></th>
			<th>${__("Field")}</th>
			<th>${__("Current Value")}</th>
			<th>${__("Value Found")}</th>
		</tr></thead>
		<tbody>${body}</tbody>
	</table>`;
	const source = __("Source: {0}, {1}", [
		escape(result.source),
		frappe.datetime.str_to_user(result.date),
	]);
	const options = {
		title,
		size: "large",
		fields: [
			{
				fieldtype: "HTML",
				fieldname: "changes",
				options: `${intro || ""}${changes.length ? table : `<p>${up_to_date}</p>`}
				<p class="text-muted small">${source}</p>`,
			},
		],
	};
	if (changes.length) {
		options.primary_action_label = __("Apply Selected");
		options.primary_action = async () => {
			const values = {};
			dialog.$wrapper.find("input[data-index]:checked").each((_, input) => {
				for (const field of changes[input.dataset.index].fields) {
					values[field] = result.values[field] ?? "";
				}
			});
			if (validate && !validate(values)) return;
			dialog.hide();
			if (!Object.keys(values).length) return;
			// The field shows the names already found instead of the codes.
			(values.br_secondary_cnaes || []).forEach(({ cnae }, i) =>
				frappe.utils.add_link_title("BR CNAE", cnae, result.labels.br_secondary_cnaes[i])
			);
			await frm.set_value({
				...values,
				br_lookup_source: result.source,
				br_lookup_date: result.date,
			});
			if (values.br_secondary_cnaes) {
				// The list found starts closed, even if the previous one was open.
				frm.br_cnaes = null;
				brazil_compliance.show_secondary_cnaes(frm);
			}
			// Clearing a table does not mark the form as changed.
			frm.dirty();
		};
	}
	if (secondary_action) {
		options.secondary_action_label = secondary_action.label;
		options.secondary_action = () => {
			dialog.hide();
			secondary_action.action();
		};
	}
	const dialog = new frappe.ui.Dialog(options);
	dialog.show();
};

// Call a lookup and return its result, or null if it failed or if the form has moved on: it may
// show another document or value of `field` by the time the answer arrives.
brazil_compliance.run_lookup = async function (frm, { method, args, field, message }) {
	const { name, [field]: value } = frm.doc;
	// The framework already shows the error of a failed call.
	const response = await frappe
		.call({ method, args, freeze: true, freeze_message: message })
		.catch(() => null);
	return frm.doc.name === name && frm.doc[field] === value ? response?.message : null;
};
