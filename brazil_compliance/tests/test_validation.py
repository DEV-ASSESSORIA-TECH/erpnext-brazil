import frappe
from frappe.tests import IntegrationTestCase

from brazil_compliance.tests.test_tax_id import VALID_ALPHANUMERIC_CNPJ, VALID_CNPJ, VALID_CPF
from brazil_compliance.validators.tax_id import validate_tax_id


def ensure_default_address_template():
	"""Saving an Address renders it; addresses outside Brazil need a default Address Template."""
	if not frappe.db.exists("Address Template", {"is_default": 1}):
		frappe.get_doc(
			{"doctype": "Address Template", "country": "Italy", "is_default": 1, "template": "{{ city }}"}
		).insert()


def new_customer(tax_id, country="Brazil"):
	"""A saved Customer, unvalidated `tax_id` set, with a primary address in `country` or no address if None."""
	customer = frappe.get_doc(
		{"doctype": "Customer", "customer_name": "Brazil Test Customer", "customer_type": "Company"}
	).insert()
	if country:
		address = frappe.get_doc(
			{
				"doctype": "Address",
				"address_title": "Brazil Test Address",
				"address_line1": "Rua Teste",
				"city": "Test City",
				"country": country,
				"links": [{"link_doctype": "Customer", "link_name": customer.name}],
			}
		).insert()
		customer.customer_primary_address = address.name
	customer.tax_id = tax_id
	return customer


def new_supplier(tax_id, country):
	return frappe.get_doc(
		{"doctype": "Supplier", "supplier_name": "Brazil Test Supplier", "country": country, "tax_id": tax_id}
	)


class TestTaxIdValidation(IntegrationTestCase):
	def setUp(self):
		ensure_default_address_template()

	def test_customer_tax_id_is_formatted(self):
		for typed, stored in (
			("52998224725", VALID_CPF),
			("11222333000181", VALID_CNPJ),
			("12abc34501de35", VALID_ALPHANUMERIC_CNPJ),
		):
			customer = new_customer(typed)
			customer.run_method("validate")
			self.assertEqual(customer.tax_id, stored)

	def test_customer_with_invalid_brazilian_tax_id(self):
		with self.assertRaises(frappe.ValidationError):
			new_customer("529.982.247-24").run_method("validate")

	def test_customer_follows_primary_address_country(self):
		# 11 digits, the shape of a CPF, but a foreign customer: not validated.
		for country in ("Italy", None):
			customer = new_customer("12345678901", country)
			customer.run_method("validate")
			self.assertEqual(customer.tax_id, "12345678901")

	def test_new_customer_with_quick_entry_address(self):
		customer = frappe.get_doc(
			{"doctype": "Customer", "customer_name": "Brazil Test Customer", "tax_id": "123"}
		)
		customer.update({"address_line1": "Rua Teste", "city": "Test City", "country": "Brazil"})
		with self.assertRaises(frappe.ValidationError):
			customer.run_method("validate")

	def test_supplier_follows_country(self):
		with self.assertRaises(frappe.ValidationError):
			new_supplier("12345", "Brazil").run_method("validate")

		supplier = new_supplier("12345", "Germany")
		supplier.run_method("validate")
		self.assertEqual(supplier.tax_id, "12345")

		supplier = new_supplier("11222333000181", "Brazil")
		supplier.run_method("validate")
		self.assertEqual(supplier.tax_id, VALID_CNPJ)

	def test_brazilian_company(self):
		company = frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": "Brazil Test Company",
				"country": "Brazil",
				"tax_id": "123",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			validate_tax_id(company)

		company.tax_id = "11222333000181"
		validate_tax_id(company)
		self.assertEqual(company.tax_id, VALID_CNPJ)
