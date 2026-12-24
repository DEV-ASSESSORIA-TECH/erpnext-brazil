"""Revenue, payroll, RBT12, factor R and effective rate of 12 months of a Simples Nacional company."""

import frappe
from frappe import _
from frappe.utils import cint

from erpnext_brazil.simples_months import (
	DOMESTIC,
	EXPORT,
	SimplesHistory,
	add_months,
	can_read_payroll,
	check_permission,
	format_month,
	get_months,
	get_period,
	uses_factor_r,
)
from erpnext_brazil.simples_tables import get_effective_rate

ANNEXES = ("Anexo I", "Anexo III", "Anexo IV", "Anexo V")


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.company:
		return [], []
	check_permission(filters.company)
	last = get_period(filters.month, filters.year)
	annex = filters.annex if filters.annex in ANNEXES else "Anexo III"
	show_payroll = can_read_payroll()
	months = get_months(add_months(last, -11), last)
	history = SimplesHistory(filters.company, months[0], last)
	with_payroll = uses_factor_r()
	data = [get_row(history, month, annex, show_payroll, with_payroll) for month in months]
	incomplete = any(row["incomplete"] for row in data)
	message = (
		_("The months marked as incomplete have revenue or payroll to enter in {0}.").format(
			frappe.bold(_("BR Simples Nacional Month"))
		)
		if incomplete
		else None
	)
	return get_columns(annex, show_payroll), data, message


def get_row(history: SimplesHistory, month, annex: str, show_payroll: bool, with_payroll: bool) -> dict:
	values = history.months[month]
	row = {
		"month": format_month(month),
		"domestic": values.domestic,
		"export": values.export,
		"source": _("Not informed") if values.missing else _("Typed") if values.informed else _("Invoices"),
		"payroll": values.payroll if show_payroll else None,
		"incomplete": 0,
	}
	calculation = history.calculate(month)
	if not calculation:
		return row
	rate = calculation.get_rate(annex.removeprefix("Anexo "))
	return row | {
		"rbt12": calculation.rbt12[DOMESTIC],
		"rbt12_export": calculation.rbt12[EXPORT],
		"year": history.get_year(month, DOMESTIC),
		"year_export": history.get_year(month, EXPORT),
		"factor_r": None if calculation.factor_r is None else calculation.factor_r * 100,
		"bracket": rate.bracket if rate else None,
		"rate": rate.rate if rate else None,
		"iss": rate.iss if rate else None,
		"incomplete": cint(
			bool(calculation.missing_revenue or (with_payroll and calculation.missing_payroll))
		),
	}


def get_columns(annex: str, show_payroll: bool) -> list[dict]:
	def column(fieldname, label, fieldtype="Currency", width=140, **values):
		if fieldtype == "Currency":
			values["options"] = "BRL"
		return {"fieldname": fieldname, "label": label, "fieldtype": fieldtype, "width": width, **values}

	payroll = [column("payroll", _("Payroll Paid"))] if show_payroll else []
	return [
		column("month", _("Month"), "Data", 90),
		column("domestic", _("Domestic Revenue")),
		column("export", _("Export Revenue")),
		column("source", _("Source"), "Data", 110),
		*payroll,
		column("rbt12", _("RBT12")),
		column("rbt12_export", _("RBT12 of Exports")),
		column("year", _("Revenue of the Year")),
		column("year_export", _("Exports of the Year")),
		column("factor_r", _("Factor R"), "Percent", 100),
		column("bracket", _("Bracket"), "Int", 80),
		column("rate", _("Effective Rate ({0})").format(annex), "Percent", 180),
		column("iss", _("Effective ISS ({0})").format(annex), "Percent", 180),
		column("incomplete", _("Incomplete"), "Check", 100),
	]
