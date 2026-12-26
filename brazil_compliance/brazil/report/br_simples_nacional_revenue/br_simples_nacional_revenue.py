"""Revenue, payroll, RBT12, factor R and effective rate of 12 months of a Simples Nacional company."""

import frappe
from frappe import _
from frappe.utils import cint

from brazil_compliance.simples_months import (
	DOMESTIC,
	EXPORT,
	Calculation,
	SimplesHistory,
	add_months,
	can_read_payroll,
	check_permission,
	format_month,
	get_missing_messages,
	get_months,
	get_period,
	uses_factor_r,
)
from brazil_compliance.simples_tables import get_effective_rate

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
	has_exports = any(row.get(field) for row in data for field in ("export", "rbt12_export", "year_export"))
	message = get_message([history.calculate(month) for month in months], with_payroll)
	return get_columns(annex, show_payroll, has_exports), data, message


def get_message(calculations: list, with_payroll: bool) -> str | None:
	"""Which months to fill in, or None when every row is complete."""
	calculations = [calculation for calculation in calculations if calculation]
	if not calculations:
		return None
	missing = Calculation(
		month=calculations[-1].month,
		rbt12={},
		factor_r=None,
		missing_revenue=sorted({month for item in calculations for month in item.missing_revenue}),
		missing_payroll=sorted({month for item in calculations for month in item.missing_payroll}),
	)
	return "<br>".join(get_missing_messages(missing, with_payroll)) or None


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


def get_columns(annex: str, show_payroll: bool, has_exports: bool) -> list[dict]:
	def column(fieldname, label, fieldtype="Currency", width=140, **values):
		if fieldtype == "Currency":
			values["options"] = "BRL"
		return {"fieldname": fieldname, "label": label, "fieldtype": fieldtype, "width": width, **values}

	def export(*args):
		return [column(*args)] if has_exports else []

	payroll = [column("payroll", _("Payroll Paid"), "Currency", 120)] if show_payroll else []
	revenue = (_("Domestic Revenue"), "Currency", 190) if has_exports else (_("Revenue"), "Currency", 120)
	# The rates come first: the columns that explain them can be out of a small screen.
	return [
		column("month", _("Month"), "Data", 85),
		column("domestic", *revenue),
		*payroll,
		column("rbt12", _("RBT12"), "Currency", 125),
		column("factor_r", _("Factor R"), "Percent", 75),
		column("bracket", _("Bracket"), "Int", 60),
		column("rate", _("Effective Rate ({0})").format(annex), "Percent", 205),
		column("iss", _("Effective ISS ({0})").format(annex), "Percent", 180),
		column("incomplete", _("Incomplete"), "Check", 100),
		*export("export", _("Export Revenue"), "Currency", 150),
		*export("rbt12_export", _("RBT12 of Exports"), "Currency", 160),
		column("year", _("Revenue of the Year"), "Currency", 130),
		*export("year_export", _("Exports of the Year"), "Currency", 160),
		column("source", _("Source"), "Data", 110),
	]
