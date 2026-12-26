from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from brazil_compliance.legal_name import get_legal_name
from brazil_compliance.tests.test_tax_id import VALID_CNPJ, VALID_CPF

WARNING = "Fill in the Legal Name"
LEGAL_NAME = "Brazil Test Alimentos Ltda"


def new_party(doctype, **values):
	name = f"Brazil Test {doctype} {frappe.generate_hash(length=8)}"
	return frappe.get_doc({"doctype": doctype, f"{doctype.lower()}_name": name, **values})


def warned():
	return any(WARNING in message.get("message", "") for message in frappe.get_message_log())


class TestLegalName(IntegrationTestCase):
	def setUp(self):
		frappe.clear_messages()

	def test_legal_name_with_native_name_as_fallback(self):
		for doctype in ("Customer", "Supplier"):
			with self.subTest(doctype=doctype):
				party = new_party(doctype).insert()
				native_name = party.get(f"{doctype.lower()}_name")
				self.assertEqual(get_legal_name(doctype, party.name), native_name)

				party.br_legal_name = LEGAL_NAME
				party.save()
				self.assertEqual(get_legal_name(doctype, party.name), LEGAL_NAME)
				self.assertEqual(party.get(f"{doctype.lower()}_name"), native_name)

	def test_company_fallback(self):
		for legal_name, expected in ((None, "Matriz"), ("  ", "Matriz"), (LEGAL_NAME, LEGAL_NAME)):
			with (
				self.subTest(legal_name=legal_name),
				patch(
					"brazil_compliance.legal_name.frappe.db.get_value", return_value=(legal_name, "Matriz")
				) as read,
			):
				self.assertEqual(get_legal_name("Company", "Matriz"), expected)
				read.assert_called_once_with("Company", "Matriz", ["br_legal_name", "company_name"])

	def test_unknown_record_and_doctype(self):
		self.assertIsNone(get_legal_name("Customer", "Brazil Test Missing"))
		with self.assertRaises(ValueError):
			get_legal_name("User", "Administrator")

	def test_available_in_jinja(self):
		customer = new_party("Customer", br_legal_name=LEGAL_NAME).insert()
		self.assertEqual(
			frappe.render_template("{{ get_legal_name('Customer', name) }}", {"name": customer.name}),
			LEGAL_NAME,
		)

	def test_warns_and_saves_with_cnpj_and_no_legal_name(self):
		for doctype in ("Customer", "Supplier"):
			with self.subTest(doctype=doctype):
				frappe.clear_messages()
				self.assertTrue(new_party(doctype, tax_id=VALID_CNPJ).insert().name)
				self.assertTrue(warned())

		frappe.clear_messages()
		company = new_party(
			"Company", country="Brazil", tax_id=VALID_CNPJ, default_currency="BRL", abbr="BTC"
		)
		company.run_method("validate")
		self.assertTrue(warned())

	def test_does_not_warn_with_legal_name_cpf_or_foreign_country(self):
		new_party("Customer", tax_id=VALID_CNPJ, br_legal_name=LEGAL_NAME).insert()
		new_party("Supplier", tax_id=VALID_CPF, country="Brazil").insert()
		new_party("Supplier", tax_id=VALID_CNPJ, country="Italy").insert()
		self.assertFalse(warned())
