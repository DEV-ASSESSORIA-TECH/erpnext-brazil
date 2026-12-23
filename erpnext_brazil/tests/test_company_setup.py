import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import getdate

from erpnext_brazil.company_setup import CHART, DEFAULT_ACCOUNTS, get_holiday_list, set_defaults
from erpnext_brazil.patches.v0_10.name_taxpayer_indicators import execute as name_taxpayer_indicators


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
