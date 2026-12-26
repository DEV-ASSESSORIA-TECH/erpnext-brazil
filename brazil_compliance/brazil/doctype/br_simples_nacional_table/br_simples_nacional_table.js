const TAXES = ["irpj", "csll", "cofins", "pis", "cbs", "cpp", "ipi", "icms", "iss", "ibs"];

frappe.ui.form.on("BR Simples Nacional Table", {
	refresh(frm) {
		// Loaded by the app: a change here would be undone by the next update.
		frm.disable_save();
		const rows = frm.doc.brackets || [];
		const taxes = TAXES.filter((tax) => rows.some((row) => row[tax]));
		const percent = (value) => (value ? `${format_number(value, null, 2)}%` : "–");
		const labels = [
			__("Bracket"),
			__("Revenue Up To"),
			__("Nominal Rate"),
			__("Amount to Deduct"),
			...taxes.map((tax) => tax.toUpperCase()),
		];
		const cell = (tag, value) => `<${tag} class="text-right">${value}</${tag}>`;
		frm.get_field("brackets_html").$wrapper.html(`<div class="table-responsive">
			<table class="table table-bordered table-condensed">
				<thead><tr>${labels.map((label) => cell("th", label)).join("")}</tr></thead>
				<tbody>${rows
					.map(
						(row) =>
							`<tr>${[
								row.idx,
								format_currency(row.up_to, "BRL"),
								percent(row.nominal_rate),
								format_currency(row.deduction, "BRL"),
								...taxes.map((tax) => percent(row[tax])),
							]
								.map((value) => cell("td", value))
								.join("")}</tr>`
					)
					.join("")}</tbody></table></div>
			<p class="text-muted">${__(
				"The columns of the taxes are their share of the effective rate, which is (RBT12 x nominal rate - amount to deduct) / RBT12."
			)}</p>`);
	},
});
