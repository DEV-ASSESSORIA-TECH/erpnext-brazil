"""Simples Nacional month by month: gross revenue, RBT12, factor R, effective rates and limits.

The revenue comes from the submitted sales invoices of every establishment with the same CNPJ root, or
from `BR Simples Nacional Month`, which also has the payroll. CGSN Resolution 140/2018: the rules for
months until 2026 and from 2027 are different, see `get_window`.
"""

import datetime
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

import frappe
from frappe import _
from frappe.query_builder import Case
from frappe.query_builder.functions import Coalesce, Min, Sum
from frappe.utils import cint, flt, getdate

from brazil_compliance.simples_nacional import ME_EPP, situation_from_crt
from brazil_compliance.simples_tables import EffectiveRate, get_effective_rate

DOCTYPE = "BR Simples Nacional Month"
# First day of the rules of CGSN Resolutions 190 and 196/2026.
NEW_RULES = datetime.date(2027, 1, 1)

# Values of the Select `month`.
MONTHS = (
	"January",
	"February",
	"March",
	"April",
	"May",
	"June",
	"July",
	"August",
	"September",
	"October",
	"November",
	"December",
)

# Values of the Select `br_simples_annex` of Item. Goods are always Anexo I.
ANNEX_III, ANNEX_IV, ANNEX_BY_FACTOR = "Anexo III", "Anexo IV", "Anexo III ou V (Fator R)"
ANNEX_OPTIONS = (ANNEX_III, ANNEX_IV, ANNEX_BY_FACTOR)
FACTOR_LIMIT = 0.28

DOMESTIC, EXPORT = "domestic", "export"
MARKETS = (DOMESTIC, EXPORT)
EXPORT_OF_SERVICE = "Exportação de Serviço"

SUBLIMIT, LIMIT = 3_600_000, 4_800_000
START_RATE = 2
"""ISS withheld in the first months of activity, in percent."""


def add_months(month: datetime.date, count: int) -> datetime.date:
	"""First day of the month `count` months after `month`."""
	index = month.year * 12 + month.month - 1 + count
	return datetime.date(index // 12, index % 12 + 1, 1)


def get_months(first: datetime.date, last: datetime.date) -> list[datetime.date]:
	return [add_months(first, i) for i in range(count_months(first, last))]


def count_months(first: datetime.date, last: datetime.date) -> int:
	"""Months from `first` to `last`, both included; zero or less when `last` comes first."""
	return (last.year - first.year) * 12 + last.month - first.month + 1


def to_month(value) -> datetime.date:
	return getdate(value).replace(day=1)


def get_period(month: str | None, year: int | str | None) -> datetime.date:
	"""First day of a month chosen by its name and year."""
	if month not in MONTHS or not 2000 <= cint(year) <= 2100:
		frappe.throw(_("Enter the month and the year with 4 digits"), title=_("Invalid Month"))
	return datetime.date(cint(year), MONTHS.index(month) + 1, 1)


def format_month(month: datetime.date) -> str:
	return f"{month.month:02d}/{month.year}"


def get_window(month: datetime.date, start: datetime.date | None, lag: int | None = None):
	"""Months whose revenue decides the rate of `month`, and the factor that makes them 12 months.

	Until 2026, the 12 months before it; from 2027, the 12 months before the previous month. In the
	first year of activity (`start`), the average of the months since then. Arts. 21 and 22.
	"""
	lag = lag or (2 if month >= NEW_RULES else 1)
	last = add_months(month, -lag)
	if start and count_months(start, month) < 12 + lag:
		if lag == 1 and month == start:
			last = month
		months = get_months(start, last)
		return months, 12 / len(months) if months else 0
	return get_months(add_months(last, -11), last), 1


@dataclass
class Month:
	month: datetime.date
	domestic: float = 0
	export: float = 0
	payroll: float | None = None
	"""None when it was not informed."""
	informed: bool = False
	"""The revenue was typed, and replaces the one of the invoices."""
	recorded: bool = False
	"""Has a `BR Simples Nacional Month`, even without the payroll."""
	missing: bool = False
	"""Before the first invoice, and the revenue was not informed."""

	@property
	def revenue(self) -> float:
		return self.domestic + self.export


@dataclass
class Calculation:
	month: datetime.date
	rbt12: dict[str, float]
	factor_r: float | None
	"""None while there is payroll or revenue to inform."""
	missing_revenue: list[datetime.date] = field(default_factory=list)
	missing_payroll: list[datetime.date] = field(default_factory=list)

	def get_rate(self, annex: str, market: str = DOMESTIC) -> EffectiveRate | None:
		return get_effective_rate(annex, self.rbt12[market], self.month)

	def resolve_annex(self, option: str | None) -> str | None:
		"""`III`, `IV` or `V` for a value of `br_simples_annex`; None when it is not known."""
		if option == ANNEX_BY_FACTOR:
			if self.factor_r is None:
				return None
			return "III" if self.factor_r >= FACTOR_LIMIT - 1e-9 else "V"
		return {ANNEX_III: "III", ANNEX_IV: "IV"}.get(option)


class SimplesHistory:
	"""Months of the companies that share a CNPJ root, from `first` to `last`."""

	def __init__(self, company: str, first: datetime.date, last: datetime.date):
		self.companies = get_establishments(company)
		if message := get_currency_message(self.companies):
			frappe.throw(message, title=_("Invalid Currency"))
		self.start = get_start_of_activity(self.companies)
		# A month needs up to 14 before it. Returns can reduce every month after them, so the history
		# starts at the first one: the revenue of a month must not depend on the months asked for.
		first = add_months(first, -14)
		first = min(first, get_first_invoice_month(self.companies, is_return=1) or first)
		self.months = {month: Month(month) for month in get_months(first, last)}
		self.load_invoices()
		self.load_records()

	def load_invoices(self) -> None:
		totals = defaultdict(float)
		for row in get_invoiced_revenue(self.companies, min(self.months), max(self.months)):
			totals[row.month, row.market] += row.amount
		self.first_invoice = get_first_invoice_month(self.companies)
		for market in MARKETS:
			for month, data in self.months.items():
				setattr(data, market, flt(totals[month, market], 2))

	def load_records(self) -> None:
		records = {
			record.period: record
			for record in frappe.get_all(
				DOCTYPE,
				{
					"company": ["in", self.companies],
					"period": ["between", (min(self.months), max(self.months))],
				},
				["period", "payroll", "no_payroll", "revenue_informed", "domestic_revenue", "export_revenue"],
			)
		}
		first_known = self.first_invoice or to_month(None)
		carried = dict.fromkeys(MARKETS, 0)
		for month, data in self.months.items():
			record = records.get(month)
			data.recorded = bool(record)
			if record and (record.payroll or record.no_payroll):
				data.payroll = flt(record.payroll)
			data.informed = bool(record and record.revenue_informed)
			data.missing = (
				not data.informed and month < first_known and not (self.start and month < self.start)
			)
			for market in MARKETS:
				if data.informed:
					setattr(data, market, flt(record.get(f"{market}_revenue")))
					carried[market] = 0
					continue
				# Returns above the revenue of the month reduce the next ones (art. 17).
				value = flt(getattr(data, market) + carried[market], 2)
				setattr(data, market, max(value, 0))
				carried[market] = min(value, 0)

	def calculate(self, month: datetime.date, lag: int | None = None) -> Calculation | None:
		"""None before the start of activity."""
		if self.start and month < self.start:
			return None
		window, factor = get_window(month, self.start, lag)
		months = [self.months[item] for item in window]
		missing_payroll = [data.month for data in months if data.payroll is None]
		missing_revenue = [data.month for data in months if data.missing]
		payroll = sum(data.payroll or 0 for data in months)
		revenue = sum(data.revenue for data in months)
		return Calculation(
			month=month,
			rbt12={
				market: flt(sum(getattr(data, market) for data in months) * factor, 2) for market in MARKETS
			},
			factor_r=None
			if missing_payroll or missing_revenue
			else get_factor_r(payroll, revenue, has_months=bool(months)),
			missing_revenue=missing_revenue,
			missing_payroll=missing_payroll,
		)

	def get_year(self, month: datetime.date, market: str) -> float:
		"""Revenue from January to `month`."""
		months = get_months(month.replace(month=1), month)
		return flt(sum(getattr(self.months[item], market) for item in months), 2)

	def get_limits(self, year: int) -> tuple[float, float]:
		"""Sublimit and limit of a year, in proportion to the months of activity in the first one."""
		months = 13 - self.start.month if self.start and self.start.year == year else 12
		return SUBLIMIT / 12 * months, LIMIT / 12 * months


def get_factor_r(payroll: float, revenue: float, has_months: bool = True) -> float:
	"""Payroll divided by revenue, with the values that art. 26 gives when one of them is zero."""
	if not has_months:
		return FACTOR_LIMIT
	if payroll > 0 and revenue > 0:
		return payroll / revenue
	return FACTOR_LIMIT if payroll > 0 else 0.01


def get_cnpj_root(tax_id: str | None) -> str | None:
	digits = "".join(char for char in (tax_id or "").upper() if char.isalnum())
	return digits[:8] if len(digits) == 14 else None


def get_establishments(company: str) -> list[str]:
	"""Companies with the CNPJ root of `company`, which are one taxpayer; only itself without a CNPJ."""
	root = get_cnpj_root(frappe.db.get_value("Company", company, "tax_id"))
	if not root:
		return [company]
	companies = frappe.get_all("Company", {"country": "Brazil"}, ["name", "tax_id"], order_by="creation")
	names = [row.name for row in companies if get_cnpj_root(row.tax_id) == root]
	return names if company in names else [company, *names]


def get_currency_message(companies: list[str]) -> str | None:
	"""The revenue is in the currency of the company, and the tables and limits are in BRL."""
	others = frappe.get_all(
		"Company", {"name": ["in", companies], "default_currency": ["!=", "BRL"]}, pluck="name"
	)
	return _("the currency of {0} is not BRL").format(", ".join(others)) if others else None


def validate_cnpj_root(doc, method=None) -> None:
	"""`validate` hook for Company: a new CNPJ root or country cannot join two records of a month."""
	before = doc.get_doc_before_save()
	root = get_cnpj_root(doc.tax_id)
	if not before or not root or doc.country != "Brazil":
		return
	if get_cnpj_root(before.tax_id) == root and before.country == doc.country:
		return
	periods = frappe.get_all(DOCTYPE, {"company": doc.name}, pluck="period")
	companies = frappe.get_all("Company", {"country": "Brazil", "name": ["!=", doc.name]}, ["name", "tax_id"])
	others = [row.name for row in companies if get_cnpj_root(row.tax_id) == root]
	if not periods or not others:
		return
	repeated = frappe.get_all(
		DOCTYPE,
		{"company": ["in", others], "period": ["in", periods]},
		pluck="period",
		order_by="period",
	)
	if repeated:
		frappe.throw(
			_(
				"Companies with the same CNPJ root have one record for each month in {0}. Delete the repeated ones before you change the CNPJ: {1}"
			).format(frappe.bold(_(DOCTYPE)), join_months(repeated)),
			title=_("Duplicate Month"),
		)


def get_start_of_activity(companies: list[str]) -> datetime.date | None:
	"""Month of the oldest Date of Establishment."""
	dates = frappe.get_all(
		"Company",
		{"name": ["in", companies], "date_of_establishment": ["is", "set"]},
		pluck="date_of_establishment",
	)
	return to_month(min(dates)) if dates else None


def get_first_invoice_month(companies: list[str], is_return: int | None = None) -> datetime.date | None:
	invoice = frappe.qb.DocType("Sales Invoice")
	query = (
		frappe.qb.from_(invoice)
		.select(Min(invoice.posting_date))
		.where((invoice.docstatus == 1) & invoice.company.isin(companies) & (invoice.is_opening != "Yes"))
	)
	if is_return is not None:
		query = query.where(invoice.is_return == is_return)
	day = query.run()[0][0]
	return to_month(day) if day else None


def get_invoiced_revenue(
	companies: list[str], first: datetime.date, last: datetime.date, detailed: bool = False
) -> list[frappe._dict]:
	"""Net amount of the invoiced items by `month` and `market`, without fixed assets and invoices between
	the establishments. `detailed` adds what the PGDAS-D asks for.

	Returned goods count in the month of the return. Returned services count in the month of their
	invoice, as a cancellation, and so does what was invoiced until 2026 and returned later (arts. 17, 18
	and 144-C).
	"""
	invoice, row = frappe.qb.DocType("Sales Invoice"), frappe.qb.DocType("Sales Invoice Item")
	original = invoice.as_("original")
	item, address = frappe.qb.DocType("Item"), frappe.qb.DocType("Address")
	customer = frappe.qb.DocType("Customer")
	is_goods = Coalesce(item.is_stock_item, 0)
	in_original_month = original.name.isnotnull() & (
		(is_goods == 0) | ((original.posting_date < NEW_RULES) & (invoice.posting_date >= NEW_RULES))
	)
	day = Case().when(in_original_month, original.posting_date).else_(invoice.posting_date)
	is_service = Case().when(Coalesce(row.br_national_service, "") != "", 1).else_(0)
	# Those invoiced before the field existed have only the one of the item.
	annex = Case().when(Coalesce(row.br_simples_annex, "") != "", row.br_simples_annex)
	annex = annex.else_(item.br_simples_annex)
	groups = [
		day.as_("day"),
		is_goods.as_("is_goods"),
		is_service.as_("is_service"),
		invoice.br_iss_taxation,
		address.country,
	]
	if detailed:
		groups += [
			invoice.company,
			annex.as_("annex"),
			invoice.br_iss_withheld,
			invoice.br_iss_suspension,
			invoice.br_iss_municipality,
			customer.br_public_administration,
		]
	query = (
		frappe.qb.from_(row)
		.join(invoice)
		.on(row.parent == invoice.name)
		.left_join(original)
		.on((invoice.is_return == 1) & (original.name == invoice.return_against))
		.left_join(item)
		.on(item.name == row.item_code)
		.left_join(address)
		.on(
			address.name
			== Case()
			.when(Coalesce(invoice.shipping_address_name, "") != "", invoice.shipping_address_name)
			.else_(invoice.customer_address)
		)
		.left_join(customer)
		.on(customer.name == invoice.customer)
		.select(*groups, Sum(row.base_net_amount).as_("amount"))
		.where((invoice.docstatus == 1) & (invoice.is_opening != "Yes"))
		.where(invoice.company.isin(companies))
		.where(invoice.posting_date >= first)
		.where((day >= first) & (day < add_months(last, 1)))
		.where(Coalesce(item.is_fixed_asset, 0) == 0)
		.where(
			(Coalesce(invoice.is_internal_customer, 0) == 0)
			| Coalesce(invoice.represents_company, "").notin(companies)
		)
	)
	for group in groups:
		query = query.groupby(group)
	rows = query.run(as_dict=True)
	for data in rows:
		data.month = to_month(data.day)
		if data.is_service:
			is_export = data.br_iss_taxation == EXPORT_OF_SERVICE
		else:
			is_export = bool(data.country and data.country != "Brazil")
		data.market = EXPORT if is_export else DOMESTIC
	return rows


def get_calculation(company: str, on_date) -> Calculation | None:
	"""RBT12 and factor R of the month of `on_date`. The caller checks permissions."""
	month = to_month(on_date)
	return SimplesHistory(company, month, month).calculate(month)


def get_withholding_rate(company: str, annexes: Iterable[str | None], on_date) -> tuple[float, str | None]:
	"""ISS rate that the invoice informs when the customer withholds it, and why it is not known.

	Art. 27: 2% in the month of start of activity and, from 2027, also in the next one. Then the
	effective ISS of the annex, always over the 12 months before the previous month.
	"""
	month = to_month(on_date)
	if message := get_currency_message(get_establishments(company)):
		return 0, message
	history = SimplesHistory(company, month, month)
	if history.start:
		age = count_months(history.start, month)
		if age == 1 or (age == 2 and month >= NEW_RULES):
			return START_RATE, None
	calculation = history.calculate(month, lag=2)
	if not calculation:
		return 0, _("the invoice is before the Date of Establishment of the company")
	options = set(annexes)
	if None in options or "" in options:
		return 0, _("a service has no Simples Nacional annex in its item")
	if calculation.missing_revenue:
		return 0, _("the revenue of {0} is not informed").format(join_months(calculation.missing_revenue))
	if ANNEX_BY_FACTOR in options and calculation.missing_payroll:
		return 0, _("the payroll of {0} is not informed").format(join_months(calculation.missing_payroll))
	resolved = {calculation.resolve_annex(option) for option in options}
	if len(resolved) != 1:
		return 0, _("the services have different Simples Nacional annexes")
	rate = calculation.get_rate(resolved.pop())
	if not rate:
		return 0, _("there is no Simples Nacional table for this date")
	return flt(rate.iss, 2), None


def uses_factor_r() -> bool:
	"""The payroll matters only with services subject to factor R."""
	return bool(frappe.db.exists("Item", {"br_simples_annex": ANNEX_BY_FACTOR, "disabled": 0}))


def get_missing_messages(calculation: Calculation, with_payroll: bool = True) -> list[str]:
	messages = []
	if calculation.missing_revenue:
		messages.append(
			_("The RBT12 is incomplete: enter the revenue of {0}.").format(
				join_months(calculation.missing_revenue)
			)
		)
	if with_payroll and calculation.missing_payroll:
		messages.append(
			_("Factor R was not calculated: enter the payroll of {0}.").format(
				join_months(calculation.missing_payroll)
			)
		)
	return messages


def join_months(months: list[datetime.date]) -> str:
	"""`01/2026 to 11/2026` when there is no gap, otherwise each of them."""
	if len(months) > 2 and count_months(months[0], months[-1]) == len(months):
		return _("{0} to {1}").format(format_month(months[0]), format_month(months[-1]))
	return ", ".join(format_month(month) for month in months)


def is_in_simples(company: str) -> bool:
	"""ME or EPP: the MEI pays fixed amounts and has its own limit."""
	situation = situation_from_crt(frappe.db.get_value("Company", company, "br_crt"))
	return bool(situation and situation.option == ME_EPP)


def check_permission(company: str) -> None:
	"""The figures are of every establishment, so the user must read all of them."""
	frappe.has_permission(DOCTYPE, "read", throw=True)
	for name in get_establishments(company):
		frappe.has_permission("Company", "read", name, throw=True)


def can_read_payroll() -> bool:
	return 1 in frappe.get_meta(DOCTYPE).get_permlevel_access("read")
