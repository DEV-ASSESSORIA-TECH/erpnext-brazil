"""Defaults of a new Company in Brazil: currency, chart of accounts, default accounts and holidays.

ERPNext creates the accounts, warehouses and cost centers in the `on_update` of the Company, and
picks as default any account of the right type. The Brazilian chart has several of each, so the
defaults are chosen here by name, after ERPNext finishes. Existing companies are never changed.
"""

import frappe
from frappe.utils import getdate

CURRENCY = "BRL"
CHART = "Brasileira - Planilha de Contas"

# Company field: account of the Brazilian chart.
DEFAULT_ACCOUNTS = {
	"default_receivable_account": "Clientes",
	"default_payable_account": "Fornecedores",
	"default_bank_account": "Bancos",
	"default_cash_account": "Caixa",
	"default_income_account": "Receita da Prestação de Serviços – Mercado Interno",  # noqa: RUF001
	"service_expense_account": "Custo dos Serviços Prestados em Geral",
	"round_off_account": "Arredondamentos",
	"br_iss_expense_account": "(-) ISS 1",
	"br_iss_payable_account": "ISS a Recolher",
}
# Type the chart leaves empty or, for the cash account, sets as Bank.
ACCOUNT_TYPES = {"Caixa": "Cash", "(-) ISS 1": "Tax"}
# Account missing from the chart: account in the same group, type.
NEW_ACCOUNTS = {
	"Arredondamentos": ("(-) Outras Despesas Financeiras 1", "Round Off"),
	"ISS a Recolher": ("Tributos Municipais a Recolher", "Tax"),
}

HOLIDAY_LIST = "Feriados Nacionais do Brasil"
HOLIDAY_YEARS = 5


def set_defaults(doc, method=None):
	"""`before_validate` hook for Company. Fills only what was left empty."""
	if not doc.is_new() or doc.get("country") != "Brazil":
		return
	doc.default_currency = doc.default_currency or CURRENCY
	# ERPNext would use its generic chart. A subsidiary copies the chart of its parent company.
	based_on_company = doc.create_chart_of_accounts_based_on == "Existing Company"
	if not (doc.chart_of_accounts or doc.existing_company or doc.parent_company or based_on_company):
		doc.create_chart_of_accounts_based_on = "Standard Template"
		doc.chart_of_accounts = CHART


def set_up_company(doc, method=None):
	"""`on_update` hook for Company, which runs after ERPNext creates the accounts. Only on creation."""
	if not doc.flags.in_insert or doc.get("country") != "Brazil":
		return
	set_default_accounts(doc)
	if not doc.default_holiday_list:
		doc.db_set("default_holiday_list", get_holiday_list())


def set_default_accounts(doc) -> None:
	"""Choose the default accounts of a company with the Brazilian chart, or with a copy of it."""
	if doc.chart_of_accounts != CHART and not doc.existing_company:
		return
	if not all(get_account(doc.name, sibling) for sibling, _type in NEW_ACCOUNTS.values()):
		return

	for account_name, (sibling, account_type) in NEW_ACCOUNTS.items():
		if not get_account(doc.name, account_name):
			create_account(doc.name, account_name, sibling, account_type)
	for account_name, account_type in ACCOUNT_TYPES.items():
		if name := get_account(doc.name, account_name):
			account = frappe.get_doc("Account", name)
			if account.account_type != account_type:
				account.account_type = account_type
				account.flags.ignore_permissions = True
				account.save()

	for field, account_name in DEFAULT_ACCOUNTS.items():
		if account := get_account(doc.name, account_name):
			doc.db_set(field, account)
	if doc.default_cash_account:
		doc.set_mode_of_payment_account()


def get_account(company: str, account_name: str) -> str | None:
	return frappe.db.get_value(
		"Account", {"company": company, "account_name": account_name, "is_group": 0, "disabled": 0}
	)


def create_account(company: str, account_name: str, sibling: str, account_type: str) -> None:
	account = frappe.get_doc(
		{
			"doctype": "Account",
			"account_name": account_name,
			"company": company,
			"parent_account": frappe.db.get_value("Account", get_account(company, sibling), "parent_account"),
			"account_type": account_type,
		}
	)
	account.flags.ignore_permissions = True
	account.insert()


def get_holiday_list() -> str:
	"""The list of national holidays in force, created when there is none."""
	from holidays import country_holidays

	today = getdate()
	filters = {
		"holiday_list_name": ["like", f"{HOLIDAY_LIST}%"],
		"from_date": ["<=", today],
		"to_date": [">=", today],
	}
	if name := frappe.db.get_value("Holiday List", filters, order_by="to_date desc"):
		return name

	last_year = today.year + HOLIDAY_YEARS - 1
	holidays = country_holidays("BR", years=range(today.year, last_year + 1), language="pt_BR")
	holiday_list = frappe.get_doc(
		{
			"doctype": "Holiday List",
			"holiday_list_name": f"{HOLIDAY_LIST} {today.year}-{last_year}",
			"from_date": f"{today.year}-01-01",
			"to_date": f"{last_year}-12-31",
			"country": "BR",
			"holidays": [
				{"holiday_date": day, "description": description}
				for day, description in sorted(holidays.items())
			],
		}
	)
	holiday_list.flags.ignore_permissions = True
	return holiday_list.insert().name
