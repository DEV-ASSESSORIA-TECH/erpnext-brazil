import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, get_link_to_form, getdate

from brazil_compliance.simples_alerts import get_alerts
from brazil_compliance.simples_months import (
	DOMESTIC,
	EXPORT,
	MONTHS,
	SimplesHistory,
	add_months,
	can_read_payroll,
	check_permission,
	format_month,
	get_establishments,
	get_missing_messages,
	get_months,
	get_period,
	get_window,
	is_in_simples,
	to_month,
	uses_factor_r,
)

SUMMARY_ANNEXES = ("I", "III", "IV", "V")
# The rates of this month and the previous one depend on them.
PREVIOUS_MONTHS = 14
MAX_PREVIOUS_MONTHS = 36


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
		if self.payroll:
			self.no_payroll = 0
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
		window, _factor = get_window(month, history.start)
		months = get_months(min([add_months(month, -12), *window]), month)
		return {
			"title": self.title,
			"alerts": get_alerts(history, month),
			"missing": get_missing_messages(calculation, with_payroll=uses_factor_r()),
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
def get_missing_months(company: str, month: str | None = None, count: int = PREVIOUS_MONTHS) -> list[dict]:
	"""What to fill in of the `count` months before `month`, by default the current one: months without a
	record, without revenue or, when there are services subject to factor R, without payroll. The revenue is
	the one of the invoices, kept in `invoiced`, or typed; None when there were no invoices yet."""
	frappe.has_permission("BR Simples Nacional Month", "create", throw=True)
	check_permission(company)
	last = add_months(min(to_month(month), to_month(None)), -1)
	first = add_months(last, 1 - max(1, min(cint(count), MAX_PREVIOUS_MONTHS)))
	history = SimplesHistory(company, first, last)
	with_payroll = uses_factor_r()

	def is_missing(data) -> bool:
		return not data.recorded or data.missing or (with_payroll and data.payroll is None)

	return [
		{
			"month": format_month(month),
			"domestic_revenue": None if data.missing else data.domestic,
			"export_revenue": data.export,
			"invoiced": None if data.missing or data.informed else [data.domestic, data.export],
		}
		for month, data in history.months.items()
		if month >= first and is_missing(data) and not (history.start and month < history.start)
	]


@frappe.whitelist(methods=["POST"])
def save_months(
	company: str, rows: str | list, month: str | None = None, count: int = PREVIOUS_MONTHS
) -> int:
	"""Create or complete the months of `get_missing_months`. A revenue equal to the one in `invoiced` keeps coming from
	the invoices, even if they changed since then; a different one, or of a month before the first invoice,
	is saved as typed. An empty payroll is not informed."""
	rows = json.loads(rows) if isinstance(rows, str) else rows
	# Zero changes the rates, so it is never assumed.
	if empty := [
		row.get("month")
		for row in rows
		if any(row.get(field) in (None, "") for field in ("domestic_revenue", "export_revenue"))
	]:
		frappe.throw(_("Enter the revenue of {0}. Enter 0 when there was none.").format(", ".join(empty)))
	missing = {row["month"]: row for row in get_missing_months(company, month, count)}
	establishments = get_establishments(company)
	for row in rows:
		current = missing.get(row.get("month"))
		if not current:
			frappe.throw(_("Reload the page: {0} was already filled in").format(row.get("month")))
		number, year = current["month"].split("/")
		revenue = {field: flt(row.get(field), 2) for field in ("domestic_revenue", "export_revenue")}
		invoiced = row["invoiced"] if "invoiced" in row else current["invoiced"]
		from_invoices = bool(invoiced) and [flt(value, 2) for value in invoiced] == list(revenue.values())
		payroll = row.get("payroll")
		period = get_period(MONTHS[int(number) - 1], year)
		filters = {"company": ["in", establishments], "period": period}
		if name := frappe.db.get_value("BR Simples Nacional Month", filters):
			doc = frappe.get_doc("BR Simples Nacional Month", name)
		else:
			doc = frappe.new_doc("BR Simples Nacional Month")
			doc.update({"company": company, "month": MONTHS[period.month - 1], "year": period.year})
		if payroll not in (None, ""):
			doc.update({"payroll": flt(payroll, 2), "no_payroll": int(not flt(payroll, 2))})
		doc.update({"revenue_informed": int(not from_invoices), **({} if from_invoices else revenue)})
		doc.save()
	return len(rows)
