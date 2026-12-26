from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from brazil_compliance import printing
from brazil_compliance.legal_name import get_legal_name

PAYABLE, EXPENSE = "Brazil Test ISS a Recolher", "Brazil Test ISS sobre Serviços"


class TestPrinting(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		frappe.clear_cache(doctype=printing.DOCTYPE)

	def render(self, *taxes, **values):
		"""The template with an unsaved invoice: a site without the setup wizard has no Company."""
		doc = frappe.new_doc("Sales Invoice")
		doc.update(
			{
				"name": "BR-TEST-1",
				"company": "Brazil Test Print Company",
				"customer_name": "Cliente <b>A</b>",
				"currency": "BRL",
				"posting_date": "2026-12-23",
				"items": [{"item_name": "Software", "qty": 10, "uom": "Hour", "rate": 150, "amount": 1500}],
				"taxes": [
					{"account_head": account, "description": text, "tax_amount": amount}
					for account, text, amount in taxes
				],
				"total": 1500,
				"grand_total": 1500 + sum(amount for _account, _text, amount in taxes),
				**values,
			}
		)
		company = frappe._dict(
			country="Brazil",
			br_state_registration="13.000.000-0",
			br_iss_expense_account=EXPENSE,
			br_iss_payable_account=PAYABLE,
		)
		get_value = frappe.db.get_value

		def fake(doctype, *args, **kwargs):
			if doctype == "Company" and args[0] == doc.company and kwargs.get("as_dict"):
				return company
			return get_value(doctype, *args, **kwargs)

		template = frappe.get_app_path(
			"brazil_compliance", "brazil", "print_format", "br_sales_invoice", "br_sales_invoice.html"
		)
		with open(template) as file, patch.object(frappe.db, "get_value", fake):
			return frappe.get_jenv().from_string(file.read()).render({"doc": doc})

	def test_iss_without_withholding_is_not_a_line_for_the_customer(self):
		html = self.render((PAYABLE, "ISS a recolher", 75), (EXPENSE, "ISS deduzido", -75))
		self.assertNotIn("ISS a recolher", html)
		self.assertNotIn("ISS deduzido", html)

	def test_withheld_iss_and_other_taxes_are_shown(self):
		html = self.render((EXPENSE, "ISS retido", -75), ("Frete", "Frete cobrado", 20))
		self.assertIn("ISS retido", html)
		self.assertIn("Frete cobrado", html)

	def test_tax_included_in_the_price_is_identified(self):
		self.assertNotIn("Imposto (", self.render(("Tax", "Imposto", 100)))
		html = self.render(
			taxes=[
				{
					"account_head": "Tax",
					"description": "Imposto",
					"tax_amount": 100,
					"included_in_print_rate": 1,
				}
			]
		)
		self.assertIn("Imposto (", html)

	def test_outstanding_amount_in_the_currency_of_the_account(self):
		values = {
			"docstatus": 1,
			"currency": "USD",
			"party_account_currency": "BRL",
			"base_grand_total": 7500,
		}
		label = frappe._("Outstanding Amount")
		self.assertNotIn(label, self.render(outstanding_amount=7500, **values))
		self.assertIn(label, self.render(outstanding_amount=7000, **values))

	def test_identification(self):
		html = self.render(company_tax_id="11.222.333/0001-81", tax_id="33.000.167/0001-01")
		for text in ("11.222.333/0001-81", "33.000.167/0001-01", "13.000.000-0", "NFS-e"):
			self.assertIn(text, html)
		self.assertIn("Cliente &lt;b&gt;A&lt;/b&gt;", html)
		self.assertIsNone(get_legal_name("Company", "Brazil Test Print Company"))

	def test_amount_in_words(self):
		with patch.object(frappe.local, "lang", "pt-BR"):
			self.assertEqual(
				printing.get_amount_in_words(1425.5, "BRL"),
				"Mil, quatrocentos e vinte e cinco reais e cinquenta centavos",
			)
			self.assertIsNone(printing.get_amount_in_words(10, "USD"))
		with patch.object(frappe.local, "lang", "en"):
			self.assertIsNone(printing.get_amount_in_words(10, "BRL"))

	def test_default_print_format_keeps_the_choice_of_the_site(self):
		def set_default(value):
			frappe.make_property_setter(
				{
					"doctype": printing.DOCTYPE,
					"doctype_or_field": "DocType",
					"property": "default_print_format",
					"value": value,
					"property_type": "Link",
				},
				validate_fields_for_doctype=False,
			)
			frappe.clear_cache(doctype=printing.DOCTYPE)
			printing.set_default_print_format()
			return frappe.get_meta(printing.DOCTYPE).default_print_format

		self.assertEqual(set_default(printing.NATIVE_PRINT_FORMAT), printing.PRINT_FORMAT)
		self.assertEqual(set_default("Sales Invoice Modern"), "Sales Invoice Modern")
