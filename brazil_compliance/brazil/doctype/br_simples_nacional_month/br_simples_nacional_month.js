const money = (value) => format_currency(value, "BRL");
const percent = (value) => `${format_number(value, null, 2)}%`;

const get_table = function (labels, rows) {
	const cell = (tag, value, i) => `<${tag} class="${i ? "text-right" : ""}">${value}</${tag}>`;
	return `<div class="table-responsive"><table class="table table-bordered table-condensed">
		<thead><tr>${labels.map((label, i) => cell("th", label, i)).join("")}</tr></thead>
		<tbody>${rows
			.map((row) => `<tr>${row.map((value, i) => cell("td", value, i)).join("")}</tr>`)
			.join("")}</tbody></table></div>`;
};

const get_market = function (market, sublimit, several) {
	const name = market.market === "export" ? __("Exports") : __("Domestic Market");
	const values = [
		[__("RBT12"), money(market.rbt12)],
		[__("Revenue of the Year"), money(market.year)],
		[__("Remaining to the Sublimit"), money(market.remaining)],
	];
	return `${several ? `<h5>${name}</h5>` : ""}
		<div class="br-figures">${values
			.map(([label, value]) => `<div><span class="text-muted">${label}</span><b>${value}</b></div>`)
			.join("")}</div>
		${get_table(
			[__("Annex"), __("Bracket"), __("Nominal Rate"), __("Effective Rate"), __("Effective ISS")],
			market.rates.map((rate) => [
				rate.annex,
				__("{0} of 6", [rate.bracket]),
				percent(rate.nominal_rate),
				`<b>${percent(rate.rate)}</b>`,
				rate.iss ? percent(rate.iss) : "–",
			])
		)}`;
};

const get_factor_r = function (factor) {
	if (factor === null) return "";
	const annex = factor >= 0.28 - 1e-9 ? "Anexo III" : "Anexo V";
	return `<p>${__("Factor R")}: <b>${percent(factor * 100)}</b> · ${__(
		"services subject to factor R are in {0}",
		[`<b>${annex}</b>`]
	)}</p>`;
};

const get_months = function ({ months, show_payroll }) {
	const source = (row) =>
		row.missing ? __("Not informed") : row.informed ? __("Typed") : __("Invoices");
	const labels = [__("Month"), __("Domestic Revenue"), __("Export Revenue"), __("Source")];
	if (show_payroll) labels.push(__("Payroll Paid"));
	return `<details><summary style="cursor: pointer">${__("Revenue month by month")}</summary>
		<div class="mt-2">${get_table(
			labels,
			months.map((row) => {
				const values = [row.month, money(row.domestic), money(row.export), source(row)];
				if (show_payroll) {
					values.push(row.payroll === null ? __("Not informed") : money(row.payroll));
				}
				return values;
			})
		)}</div></details>`;
};

frappe.ui.form.on("BR Simples Nacional Month", {
	async refresh(frm) {
		if (frm.is_new()) {
			// Opened by its address: the month is created in the dialog.
			frappe.set_route("List", frm.doctype).then(() => frappe.new_doc(frm.doctype));
			return;
		}
		const { company, month, year, name } = frm.doc;
		for (const report of ["BR Simples Nacional Revenue", "BR PGDAS-D Revenue"]) {
			frm.add_custom_button(__(report), () =>
				frappe.set_route("query-report", report, { company, month, year })
			);
		}
		const field = frm.get_field("summary_html");
		field.$wrapper.empty();
		const { message } = await frm.call("get_summary");
		if (!message || !brazil_compliance.is_open(frm, name)) return;

		if (message.reason) {
			field.$wrapper.html(`<p class="text-muted">${message.reason}</p>`);
			return;
		}
		frm.dashboard.clear_headline();
		if (message.alerts.length) {
			const above = message.alerts.some(({ level }) => level > 1);
			frm.dashboard.set_headline_alert(
				message.alerts.map((alert) => alert.message).join("<br>"),
				above ? "red" : "orange"
			);
		}
		const missing = message.missing
			.map((text) => `<p class="text-warning">${frappe.utils.escape_html(text)}</p>`)
			.join("");
		field.$wrapper.html(
			`${missing}${get_factor_r(message.factor_r)}${message.markets
				.map((market) => get_market(market, message.sublimit, message.markets.length > 1))
				.join("")}${get_months(message)}`
		);
		if (missing && frappe.model.can_create(frm.doctype)) {
			$(`<button type="button" class="btn btn-default btn-sm mb-3">${__(
				"Fill In Previous Months"
			)}</button>`)
				.on("click", () =>
					brazil_compliance.simples.fill_previous_months(company, () => frm.reload_doc(), {
						month: frm.doc.period,
					})
				)
				.insertAfter(field.$wrapper.find(".text-warning").last());
		}
	},
});
