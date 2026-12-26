"""Revenue of a month separated as the PGDAS-D asks: CGSN Resolution 140/2018, arts. 25 and 25-A."""

from collections import defaultdict

import frappe
from frappe import _
from frappe.utils import flt, fmt_money

from brazil_compliance.simples_months import (
	ANNEX_BY_FACTOR,
	ANNEX_OPTIONS,
	EXPORT,
	SimplesHistory,
	check_permission,
	get_invoiced_revenue,
	get_missing_messages,
	get_period,
)
from brazil_compliance.validators.iss import TAXABLE


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.company:
		return [], []
	check_permission(filters.company)
	month = get_period(filters.month, filters.year)
	history = SimplesHistory(filters.company, month, month)
	calculation = history.calculate(month)
	totals = defaultdict(float)
	for row in get_invoiced_revenue(history.companies, month, month, detailed=True):
		totals[get_group(row, calculation)] += row.amount
	fields = ("company", "annex", "market", "iss", "municipality", "public_administration")
	data = [
		{**dict(zip(fields, group, strict=True)), "amount": flt(amount, 2)}
		for group, amount in sorted(totals.items(), key=lambda item: [str(value or "") for value in item[0]])
		if flt(amount, 2)
	]
	invoiced = flt(sum(row["amount"] for row in data), 2)
	if data:
		data.append({"annex": _("Total"), "amount": invoiced, "bold": 1})
	return get_columns(), data, get_messages(history.months[month], calculation, data, invoiced)


def get_group(row, calculation) -> tuple:
	annex = "Anexo I" if row.is_goods else row.annex
	if annex == ANNEX_BY_FACTOR and calculation and (resolved := calculation.resolve_annex(annex)):
		annex = f"Anexo {resolved}"
	elif not row.is_goods and annex not in ANNEX_OPTIONS:
		annex = _("No annex")
	return (
		row.company,
		annex,
		_("Foreign Market") if row.market == EXPORT else _("Domestic Market"),
		get_iss_situation(row),
		get_municipality(row.br_iss_municipality) if row.is_service else None,
		_("Yes") if row.br_public_administration else _("No"),
	)


def get_municipality(code: str | None) -> str | None:
	"""Name and UF: the exported file would have only the code of a link."""
	return frappe.get_cached_value("BR Municipality", code, "title") if code else None


def get_iss_situation(row) -> str | None:
	if row.is_goods:
		return None
	if not row.is_service:
		return _("No national tax code")
	if row.br_iss_taxation and row.br_iss_taxation != TAXABLE:
		return _(row.br_iss_taxation)
	if row.br_iss_suspension:
		return _("Suspended")
	return _("Withheld by the customer") if row.br_iss_withheld else _("In the DAS")


def get_messages(values, calculation, data: list[dict], invoiced: float) -> str | None:
	messages = []
	if values.informed:
		messages.append(
			_(
				"The revenue of this month was typed: {0}. This report shows only the {1} of the invoices."
			).format(fmt_money(values.revenue, currency="BRL"), fmt_money(invoiced, currency="BRL"))
		)
	elif flt(values.revenue - invoiced, 2):
		messages.append(
			_(
				"With the returns that exceed the revenue of a month, which reduce the next ones, the revenue of this month is {0}."
			).format(fmt_money(values.revenue, currency="BRL"))
		)
	if any(row["annex"] == _("No annex") for row in data):
		messages.append(
			_("There are services without annex. Fill in {0} in the item.").format(
				frappe.bold(_("Simples Nacional Annex"))
			)
		)
	if any(row["annex"] == ANNEX_BY_FACTOR for row in data) and calculation:
		messages += get_missing_messages(calculation)
	if any(row.get("iss") == _("No national tax code") for row in data):
		messages.append(
			_(
				"There are items without {0}, and their ISS is unknown. Fill it in for the next invoices."
			).format(frappe.bold(_("National Tax Code")))
		)
	return "<br>".join(messages) or None


def get_columns() -> list[dict]:
	return [
		{"fieldname": "annex", "label": _("Annex"), "fieldtype": "Data", "width": 170},
		{"fieldname": "market", "label": _("Market"), "fieldtype": "Data", "width": 130},
		{"fieldname": "iss", "label": _("ISS"), "fieldtype": "Data", "width": 170},
		{
			"fieldname": "municipality",
			"label": _("ISS Due In"),
			"fieldtype": "Data",
			"align": "left",
			"width": 170,
		},
		{
			"fieldname": "public_administration",
			"label": _("Public Administration"),
			"fieldtype": "Data",
			"width": 180,
		},
		{
			"fieldname": "amount",
			"label": _("Revenue"),
			"fieldtype": "Currency",
			"options": "BRL",
			"width": 120,
		},
		{
			"fieldname": "company",
			"label": _("Establishment"),
			"fieldtype": "Link",
			"options": "Company",
			"width": 220,
		},
	]
