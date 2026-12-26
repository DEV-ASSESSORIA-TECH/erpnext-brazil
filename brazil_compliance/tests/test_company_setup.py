import frappe
from erpnext.controllers.accounts_controller import get_default_taxes_and_charges, get_taxes_and_charges
from frappe.tests import IntegrationTestCase
from frappe.utils import getdate

from brazil_compliance.company_setup import (
	CHART,
	DEFAULT_ACCOUNTS,
	PURCHASE_TEMPLATE,
	SALES_TEMPLATE,
	get_holiday_list,
	set_defaults,
)
from brazil_compliance.patches.v0_10.name_taxpayer_indicators import execute as name_taxpayer_indicators


def new_company(name: str, abbr: str, **values):
	return frappe.get_doc(
		{"doctype": "Company", "company_name": name, "abbr": abbr, "country": "Brazil", **values}
	)


class TestCompanySetup(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		# ERPNext creates it in the setup wizard and needs it to create the warehouses.
		if not frappe.db.exists("Warehouse Type", "Transit"):
			frappe.get_doc({"doctype": "Warehouse Type", "name": "Transit"}).insert()

	def assert_brazilian_accounts(self, company):
		for field, account_name in DEFAULT_ACCOUNTS.items():
			self.assertEqual(
				frappe.db.get_value("Account", company.get(field), ["account_name", "company", "is_group"]),
				(account_name, company.name, 0),
				field,
			)

	def test_new_company_is_ready(self):
		company = new_company("Brazil Setup Company", "BSC").insert()
		company.reload()

		self.assertEqual(company.default_currency, "BRL")
		self.assertEqual(company.chart_of_accounts, CHART)
		self.assert_brazilian_accounts(company)
		self.assertEqual(company.default_holiday_list, get_holiday_list())
		self.assertEqual(frappe.db.get_value("Account", company.default_cash_account, "account_type"), "Cash")

		# The native validations accept the accounts chosen.
		for field in DEFAULT_ACCOUNTS:
			account = company.get(field)
			company.set(field, None)
			company.save()
			company.set(field, account)
			company.save()

		# Only on creation: what the accountant changes is kept.
		company.default_bank_account = None
		company.save()
		self.assertFalse(company.reload().default_bank_account)

		copy = new_company(
			"Brazil Setup Copy",
			"BSP",
			create_chart_of_accounts_based_on="Existing Company",
			existing_company=company.name,
		).insert()
		self.assert_brazilian_accounts(copy.reload())

	def get_templates(self, company):
		return {
			(doctype, title): is_default
			for doctype in (SALES_TEMPLATE, PURCHASE_TEMPLATE)
			for title, is_default in frappe.get_all(
				doctype, {"company": company}, ["title", "is_default"], as_list=True
			)
		}

	def test_tax_templates(self):
		company = new_company("Brazil Taxes Company", "BTC").insert().name
		templates = {
			(SALES_TEMPLATE, "ISS Retido pelo Cliente"): 0,
			(SALES_TEMPLATE, "ISS a Recolher"): 0,
			(PURCHASE_TEMPLATE, "ISS Retido de Terceiros"): 0,
		}
		self.assertEqual(self.get_templates(company), templates)
		self.assertFalse(frappe.get_all("Item Tax Template", {"company": company}))
		self.assertFalse(
			frappe.get_all("Account", {"company": company, "account_name": ["in", ["ICMS 19%", "ISS 5%"]]})
		)
		self.assertEqual(self.get_total(company, "Sales Invoice", None), 950)
		self.assertEqual(self.get_total(company, "Sales Invoice", "ISS a Recolher"), 950)
		self.assertEqual(self.get_total(company, "Sales Invoice", "ISS Retido pelo Cliente"), 902.5)
		self.assertEqual(self.get_total(company, "Purchase Invoice", "ISS Retido de Terceiros"), 902.5)

		copy = new_company(
			"Brazil Taxes Copy",
			"BTP",
			create_chart_of_accounts_based_on="Existing Company",
			existing_company=company,
		).insert()
		self.assertEqual(self.get_templates(copy.name), templates)

		# As the import of a chart of accounts does.
		frappe.get_doc("Company", company).create_default_tax_template()
		created = self.get_templates(company)
		self.assertIn((SALES_TEMPLATE, "Brazil ICMS 19%"), created)
		self.assertFalse(any(created.values()))

	def get_total(self, company, doctype, template):
		"""Total of an invoice of 950, with the taxes that its form brings."""
		master = SALES_TEMPLATE if doctype == "Sales Invoice" else PURCHASE_TEMPLATE
		if template:
			template = frappe.db.get_value(master, {"company": company, "title": template})
			taxes = get_taxes_and_charges(master, template)
		else:
			taxes = get_default_taxes_and_charges(master, company=company)["taxes"]
		invoice = frappe.get_doc(
			{
				"doctype": doctype,
				"company": company,
				"currency": "BRL",
				"conversion_rate": 1,
				"items": [{"item_name": "Suporte", "qty": 5, "rate": 190, "conversion_factor": 1}],
				"taxes": taxes or [],
			}
		)
		invoice.calculate_taxes_and_totals()
		return invoice.grand_total

	def test_other_charts_and_countries(self):
		company = new_company("Brazil Setup Standard", "BSS", chart_of_accounts="Standard").insert().name
		self.assertFalse(self.get_templates(company))
		company = new_company("Foreign Setup Taxes", "FST", country="Canada", default_currency="CAD").insert()
		self.assertIn(1, self.get_templates(company.name).values())

	def test_chosen_values_are_kept(self):
		company = new_company(
			"Brazil Setup Company", "BSC", default_currency="USD", chart_of_accounts="Standard"
		)
		set_defaults(company)
		self.assertEqual((company.default_currency, company.chart_of_accounts), ("USD", "Standard"))

		subsidiary = new_company("Brazil Setup Company", "BSC", parent_company="Parent")
		set_defaults(subsidiary)
		self.assertFalse(subsidiary.chart_of_accounts)

	def test_foreign_company_is_not_changed(self):
		company = new_company("Foreign Setup Company", "FSC", country="Italy")
		set_defaults(company)
		self.assertFalse(company.default_currency)
		self.assertFalse(company.chart_of_accounts)

	def test_holiday_list(self):
		holiday_list = frappe.get_doc("Holiday List", get_holiday_list())
		year = getdate().year
		days = {str(row.holiday_date) for row in holiday_list.holidays}
		self.assertLessEqual({f"{year}-01-01", f"{year}-09-07", f"{year}-11-20", f"{year}-12-25"}, days)
		self.assertEqual(get_holiday_list(), holiday_list.name)

	def test_patch_names_the_taxpayer_indicators(self):
		customer = frappe.get_doc(
			{"doctype": "Customer", "customer_name": "Brazil Patch Customer", "customer_type": "Company"}
		).insert()
		customer.db_set("br_taxpayer_indicator", "9")
		name_taxpayer_indicators()
		self.assertEqual(
			frappe.db.get_value("Customer", customer.name, "br_taxpayer_indicator"), "Não contribuinte"
		)
