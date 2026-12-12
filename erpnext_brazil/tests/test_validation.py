import frappe
from frappe.tests import IntegrationTestCase

from erpnext_brazil.tests.test_tax_id import VALID_ALPHANUMERIC_CNPJ, VALID_CNPJ, VALID_CPF
from erpnext_brazil.validators.tax_id import validate_tax_id


def new_customer(tax_id):
	return frappe.get_doc(
		{
			"doctype": "Customer",
			"customer_name": "Brazil Test Customer",
			"customer_type": "Company",
			"tax_id": tax_id,
		}
	)


def new_supplier(tax_id, country):
	return frappe.get_doc(
		{"doctype": "Supplier", "supplier_name": "Brazil Test Supplier", "country": country, "tax_id": tax_id}
	)


class TestTaxIdValidation(IntegrationTestCase):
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

	def test_customer_with_foreign_tax_id(self):
		customer = new_customer("DE123456789")
		customer.run_method("validate")
		self.assertEqual(customer.tax_id, "DE123456789")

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
