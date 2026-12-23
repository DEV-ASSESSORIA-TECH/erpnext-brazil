import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, get_link_to_form, getdate

from erpnext_brazil.simples_alerts import get_alerts
from erpnext_brazil.simples_months import (
	DOMESTIC,
	EXPORT,
	MONTHS,
	SimplesHistory,
	add_months,
	can_read_payroll,
	check_permission,
	format_month,
	get_establishments,
	get_months,
	get_period,
	is_in_simples,
	join_months,
	to_month,
)

SUMMARY_ANNEXES = ("I", "III", "IV", "V")
# The rates of this month and the previous one depend on them.
PREVIOUS_MONTHS = 14


class BRSimplesNacionalMonth(Document):
	"""Payroll of a month and, when it is not in the invoices, its revenue. One for each CNPJ root."""

	def autoname(self):
		self.set_period()
		abbr = frappe.db.get_value("Company", self.company, "abbr")
		self.name = f"{abbr}-{self.period:%Y-%m}"

	def validate(self):
		self.set_period()
		if self.period > to_month(None):
			frappe.throw(_("{0} has not started yet").format(self.title), title=_("Invalid Month"))
		if not self.revenue_informed:
			self.domestic_revenue = self.export_revenue = 0
		self.validate_unique()

	def set_period(self):
		self.period = get_period(self.month, self.year)
		self.title = format_month(self.period)

	def validate_unique(self):
		"""The establishments of a CNPJ root are one taxpayer."""
		establishments = get_establishments(self.company)
		# One save at a time for the taxpayer.
		frappe.db.get_value("Company", min(establishments), "name", for_update=True)
		filters = {"company": ["in", establishments], "period": self.period, "name": ["!=", self.name]}
		if other := frappe.db.get_value(self.doctype, filters):
			frappe.throw(
				_("{0} already has {1}, also for the other establishments of the same CNPJ root").format(
					get_link_to_form(self.doctype, other), self.title
				),
				title=_("Duplicate Month"),
			)

	@frappe.whitelist()
	def get_summary(self) -> dict:
		"""What the form shows below the values: alerts, RBT12, factor R, rates and the months used."""
		self.check_permission("read")
		check_permission(self.company)
		month = getdate(self.period)
		history = SimplesHistory(self.company, month, month)
		calculation = history.calculate(month)
		if not calculation:
			return {"reason": _("This month is before the Date of Establishment of the company.")}
		if not is_in_simples(self.company):
			return {"reason": _("The CRT of the company is not of Simples Nacional.")}

		sublimit, limit = history.get_limits(month.year)
		year = {market: history.get_year(month, market) for market in (DOMESTIC, EXPORT)}
		markets = [DOMESTIC] + ([EXPORT] if calculation.rbt12[EXPORT] or year[EXPORT] else [])
		show_payroll = can_read_payroll()
		months = get_months(add_months(month, -12), month)
		return {
			"title": self.title,
			"alerts": get_alerts(history, month),
			"missing": get_missing_messages(calculation),
			"factor_r": calculation.factor_r,
			"sublimit": sublimit,
			"limit": limit,
			"markets": [
				{
					"market": market,
					"rbt12": calculation.rbt12[market],
					"year": year[market],
					"remaining": max(flt(sublimit - year[market], 2), 0),
					"rates": get_rates(calculation, market),
				}
				for market in markets
			],
			"months": [
				{
					"month": format_month(item),
					"domestic": history.months[item].domestic,
					"export": history.months[item].export,
					"payroll": history.months[item].payroll if show_payroll else None,
					"informed": history.months[item].informed,
					"missing": history.months[item].missing,
				}
				for item in reversed(months)
				if not (history.start and item < history.start)
			],
			"show_payroll": show_payroll,
		}


def get_missing_messages(calculation) -> list[str]:
	messages = []
	if calculation.missing_revenue:
		messages.append(
			_("The RBT12 is incomplete: enter the revenue of {0}.").format(
				join_months(calculation.missing_revenue)
			)
		)
	if calculation.missing_payroll:
		messages.append(
			_("Factor R was not calculated: enter the payroll of {0}.").format(
				join_months(calculation.missing_payroll)
			)
		)
	return messages


def get_rates(calculation, market: str) -> list[dict]:
	rates = (calculation.get_rate(annex, market) for annex in SUMMARY_ANNEXES)
	return [
		{
			"annex": f"Anexo {rate.annex}",
			"bracket": rate.bracket,
			"nominal_rate": rate.nominal_rate,
			"rate": rate.rate,
			"iss": rate.iss,
		}
		for rate in rates
		if rate
	]


@frappe.whitelist()
def get_missing_months(company: str) -> list[dict]:
	"""Months without a record that the rates of this month and the previous one use, with the revenue of
	the invoices, or None when there were no invoices yet."""
	frappe.has_permission("BR Simples Nacional Month", "create", throw=True)
	check_permission(company)
	last = add_months(to_month(None), -1)
	first = add_months(last, 1 - PREVIOUS_MONTHS)
	history = SimplesHistory(company, first, last)
	return [
		{
			"month": format_month(month),
			"domestic_revenue": None if data.missing else data.domestic,
			"export_revenue": None if data.missing else data.export,
		}
		for month, data in history.months.items()
		if month >= first and data.payroll is None and not (history.start and month < history.start)
	]


@frappe.whitelist(methods=["POST"])
def save_months(company: str, rows: str | list) -> int:
	"""Create the months of `get_missing_months`. A revenue equal to the one of the invoices keeps coming
	from them; a different one, or of a month before the first invoice, is saved as typed."""
	rows = json.loads(rows) if isinstance(rows, str) else rows
	# Zero changes the rates, so it is never assumed.
	if empty := [
		row.get("month")
		for row in rows
		if any(row.get(field) in (None, "") for field in ("domestic_revenue", "payroll"))
	]:
		frappe.throw(
			_("Enter the revenue and the payroll of {0}. Enter 0 when there was none.").format(
				", ".join(empty)
			)
		)
	missing = {row["month"]: row for row in get_missing_months(company)}
	for row in rows:
		current = missing.get(row.get("month"))
		if not current:
			frappe.throw(_("Reload the page: {0} was already filled in").format(row.get("month")))
		number, year = current["month"].split("/")
		revenue = {field: flt(row.get(field), 2) for field in ("domestic_revenue", "export_revenue")}
		from_invoices = all(
			current[field] is not None and flt(current[field], 2) == value for field, value in revenue.items()
		)
		doc = frappe.new_doc("BR Simples Nacional Month")
		doc.update(
			{
				"company": company,
				"month": MONTHS[int(number) - 1],
				"year": int(year),
				"payroll": flt(row.get("payroll"), 2),
				"revenue_informed": int(not from_invoices),
				**({} if from_invoices else revenue),
			}
		)
		doc.insert()
	return len(rows)
