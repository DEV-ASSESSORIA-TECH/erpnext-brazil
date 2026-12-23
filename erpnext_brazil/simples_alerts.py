"""Warn, once per level and year, when the revenue comes near the Simples Nacional sublimit or limit."""

import datetime

import frappe
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification
from frappe.utils import fmt_money, getdate
from frappe.utils.user import get_users_with_role

from erpnext_brazil.simples_months import (
	DOCTYPE,
	EXPORT,
	MARKETS,
	SimplesHistory,
	get_establishments,
	is_in_simples,
	to_month,
)

RECIPIENTS = "Accounts Manager"
NEAR = 0.8
EXCESS = 1.2


def get_level(revenue: float, sublimit: float, limit: float) -> int:
	"""0 below 80% of the sublimit; then 1 near it, 2 above it, 3 more than 20% above it, 4 above the
	limit and 5 more than 20% above the limit."""
	return sum(
		revenue > value for value in (sublimit * NEAR, sublimit, sublimit * EXCESS, limit, limit * EXCESS)
	)


def get_message(level: int, revenue: float, sublimit: float, limit: float, first_year: bool) -> str:
	def money(value):
		return fmt_money(value, currency="BRL")

	if level == 1:
		return _("The revenue of the year, {0}, passed 80% of the sublimit of {1}.").format(
			money(revenue), money(sublimit)
		)
	name, value = (_("sublimit"), sublimit) if level < 4 else (_("limit"), limit)
	effect = (
		_("The ISS and ICMS leave the Simples Nacional")
		if level < 4
		else _("The company leaves the Simples Nacional")
	)
	if level in (2, 4):
		when = _("from January of next year")
	elif first_year:
		when = _("from the start of activity")
	else:
		when = _("from the next month")
	return _(
		"The revenue of the year, {0}, passed the {1} of {2}. {3} {4}: confirm with the accountant."
	).format(money(revenue), name, money(value), effect, when)


def get_alerts(history: SimplesHistory, month: datetime.date) -> list[dict]:
	"""Alerts of the year until `month`, one for each market that reached a level."""
	sublimit, limit = history.get_limits(month.year)
	first_year = bool(history.start and history.start.year == month.year)
	alerts = []
	for market in MARKETS:
		revenue = history.get_year(month, market)
		if level := get_level(revenue, sublimit, limit):
			message = get_message(level, revenue, sublimit, limit, first_year)
			if market == EXPORT:
				message = _("Exports: {0}").format(message)
			alerts.append({"market": market, "level": level, "message": message})
	return alerts


def notify() -> None:
	"""Daily job. In January, December can still receive invoices."""
	today = getdate()
	months = [to_month(today)]
	if today.month == 1:
		months.insert(0, datetime.date(today.year - 1, 12, 1))
	done = set()
	for company in frappe.get_all("Company", {"country": "Brazil"}, pluck="name", order_by="creation"):
		if company in done or not is_in_simples(company):
			continue
		done.update(get_establishments(company))
		try:
			history = SimplesHistory(company, months[0], months[-1])
			for month in months:
				for alert in get_alerts(history, month):
					notify_level(company, month.year, alert)
		except Exception:
			frappe.log_error(title=f"Simples Nacional alerts: {company}")


def notify_level(company: str, year: int, alert: dict) -> None:
	key = f"br_simples_alert:{company}:{year}:{alert['market']}"
	if int(frappe.db.get_global(key) or 0) >= alert["level"]:
		return
	users = [
		user
		for user in get_users_with_role(RECIPIENTS)
		if frappe.has_permission("Company", "read", company, user=user)
	]
	if not users:
		return
	enqueue_create_notification(
		users,
		{
			"type": "Alert",
			"document_type": "Company",
			"document_name": company,
			"title": _("{0}: Simples Nacional {1}").format(company, year),
			"description": alert["message"],
			"link": f"/desk/query-report/BR Simples Nacional Revenue?company={frappe.utils.quote(company)}",
		},
	)
	frappe.db.set_global(key, alert["level"])
