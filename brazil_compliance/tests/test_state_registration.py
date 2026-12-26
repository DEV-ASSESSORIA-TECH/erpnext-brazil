from unittest.mock import patch

import frappe
from erpbrasil.base.fiscal import ie
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.validators.address import STATES
from brazil_compliance.validators.state_registration import (
	TAXPAYER_INDICATORS,
	get_state_registration_state,
	get_taxpayer_indicator_code,
	validate_state_registration,
)

# Reference cases from erpbrasil.base v2.5.1:
# https://github.com/erpbrasil/erpbrasil.base/blob/50a444dddf091e3728a7487ea2275d171cd7b6d4/tests/test_fiscal_ie_validar.py
# https://github.com/erpbrasil/erpbrasil.base/blob/50a444dddf091e3728a7487ea2275d171cd7b6d4/tests/test_fiscal_ie_formata.py
IE_FIXTURES = {
	"AC": ("0102190200165", "0102190200161", "01.021.902/001-65"),
	"AL": ("241065550", "241065551", "24.106.555-0"),
	"AM": ("042933684", "042933681", "04.293.368-4"),
	"AP": ("030380340", "030380341", "03.038.034-0"),
	"BA": ("41902653", "41902652", "041.902.653"),
	"CE": ("063873770", "063873771", "06.387377-0"),
	"DF": ("0732709900174", "0732709900171", "07.327.099/001-74"),
	"ES": ("082376123", "082376121", "082.376.12-3"),
	"GO": ("103450599", "103450591", "10.345.059-9"),
	"MA": ("121498298", "121498291", "12.149.829-8"),
	"MG": ("2615950220092", "2615950220091", "261.595.022/00-92"),
	"MS": ("500000018", "500000019", "50.000.001-8"),
	"MT": ("00133337413", "00133337411", "00.13.33.3741-3"),
	"PA": ("151925941", "151925940", "15.192.594-1"),
	"PB": ("161435947", "161435941", "16.143.594-7"),
	"PE": ("027693368", "027693361", "0276933-68"),
	"PI": ("169609154", "169609151", "16.960.915-4"),
	"PR": ("4100161414", "4100161411", "4100161414"),
	"RJ": ("78890169", "78890161", "78.890.16-9"),
	"RN": ("200887890", "200887891", "20.088.789-0"),
	"RO": ("00000001656554", "00000001656551", "00000001656554"),
	"RR": ("240151303", "240151301", "24.015.130-3"),
	"RS": ("0240130111", "0240130110", "024/013.011-1"),
	"SC": ("255830696", "255830691", "255.830.696"),
	"SE": ("271126973", "271126971", "27.112.697-3"),
	"SP": ("692015742119", "692015742111", "692.015.742.119"),
	"TO": ("290021014", "290921014", "29.002.101-4"),
}


def new_record(**values):
	return frappe._dict(
		{
			"doctype": "Customer",
			"country": "Brazil",
			"br_state_registration": "",
			"br_taxpayer_indicator": "",
			**values,
		}
	)


class TestStateRegistrationRules(UnitTestCase):
	def test_reference_cases_cover_every_uf(self):
		self.assertEqual(set(IE_FIXTURES), set(STATES))

		for uf, (valid, invalid, formatted) in IE_FIXTURES.items():
			with self.subTest(uf=uf):
				self.assertTrue(ie.validar(uf.lower(), valid))
				self.assertFalse(ie.validar(uf.lower(), invalid))
				record = new_record(br_state_registration=valid)
				with (
					patch(
						"brazil_compliance.validators.state_registration.get_state_registration_state",
						return_value=uf,
					),
					patch(
						"brazil_compliance.validators.state_registration.get_country",
						return_value="Brazil",
					),
				):
					validate_state_registration(record)
				self.assertEqual(record.br_state_registration, formatted)

				record = new_record(br_state_registration=invalid)
				with (
					patch(
						"brazil_compliance.validators.state_registration.get_state_registration_state",
						return_value=uf,
					),
					patch(
						"brazil_compliance.validators.state_registration.get_country",
						return_value="Brazil",
					),
					self.assertRaises(frappe.ValidationError),
				):
					validate_state_registration(record)

	def test_pr_formatter_output_must_remain_valid_and_preserve_all_digits(self):
		registration = IE_FIXTURES["PR"][0]
		formatted_registration = ie.formata("pr", registration)
		self.assertFalse(ie.validar("pr", formatted_registration))

		record = new_record(br_state_registration=registration)
		with (
			patch(
				"brazil_compliance.validators.state_registration.get_state_registration_state",
				return_value="PR",
			),
			patch(
				"brazil_compliance.validators.state_registration.get_country",
				return_value="Brazil",
			),
		):
			validate_state_registration(record)

		saved_registration = record.br_state_registration
		self.assertEqual(saved_registration, IE_FIXTURES["PR"][2])
		self.assertTrue(ie.validar("pr", saved_registration))
		self.assertEqual(
			"".join(filter(str.isdigit, saved_registration)),
			"".join(filter(str.isdigit, registration)),
		)

	def test_missing_or_unknown_uf_is_rejected_before_library_call(self):
		# A Customer or Supplier without a state is saved: its address comes later.
		for doctype, state in (("Company", None), ("Customer", "Unknown"), ("Supplier", "Unknown")):
			with self.subTest(doctype=doctype, state=state):
				record = new_record(doctype=doctype, br_state_registration="123")
				with (
					patch(
						"brazil_compliance.validators.state_registration.get_state_registration_state",
						return_value=state,
					),
					patch(
						"brazil_compliance.validators.state_registration.get_country",
						return_value="Brazil",
					),
					patch("brazil_compliance.validators.state_registration.ie.validar") as validate_ie,
					self.assertRaisesRegex(frappe.ValidationError, "valid Brazilian state"),
				):
					validate_state_registration(record)
				validate_ie.assert_not_called()

	def test_empty_registration_does_not_call_library_and_indicator_is_optional(self):
		for indicator in ("", *TAXPAYER_INDICATORS):
			record = new_record(br_state_registration=" ", br_taxpayer_indicator=indicator)
			with (
				patch("brazil_compliance.validators.state_registration.ie.validar") as validate_ie,
				patch("brazil_compliance.validators.state_registration.ie.formata") as format_ie,
				patch(
					"brazil_compliance.validators.state_registration.get_country",
					return_value="Brazil",
				),
			):
				validate_state_registration(record)
			validate_ie.assert_not_called()
			format_ie.assert_not_called()

	def test_invalid_indicator_is_rejected_without_requiring_registration(self):
		record = new_record(br_taxpayer_indicator="3")
		with (
			patch(
				"brazil_compliance.validators.state_registration.get_country",
				return_value="Brazil",
			),
			self.assertRaisesRegex(frappe.ValidationError, "Taxpayer indicator"),
		):
			validate_state_registration(record)

	def test_fiscal_code_is_replaced_by_its_name(self):
		for code, name in (("1", "Contribuinte"), ("2", "Contribuinte isento"), ("9", "Não contribuinte")):
			# Also abroad: the options of the field have no codes.
			for country in ("Brazil", "Germany"):
				record = new_record(doctype="Supplier", country=country, br_taxpayer_indicator=code)
				validate_state_registration(record)
				self.assertEqual(record.br_taxpayer_indicator, name)
			self.assertEqual(get_taxpayer_indicator_code(name), code)
		self.assertIsNone(get_taxpayer_indicator_code(""))

	def test_company_without_address_uses_its_municipality(self):
		company = new_record(doctype="Company", br_state_registration="692015742119")
		with patch("brazil_compliance.validators.state_registration.get_default_address", return_value=None):
			with self.assertRaisesRegex(frappe.ValidationError, "valid Brazilian state"):
				validate_state_registration(company)
			company.br_ibge_municipality_code = "355.030-8"
			validate_state_registration(company)
		self.assertEqual(company.br_state_registration, "692.015.742.119")

	def test_indicator_does_not_require_or_forbid_registration(self):
		record = new_record(br_state_registration="692015742119", br_taxpayer_indicator="Não contribuinte")
		with (
			patch(
				"brazil_compliance.validators.state_registration.get_state_registration_state",
				return_value="SP",
			),
			patch(
				"brazil_compliance.validators.state_registration.get_country",
				return_value="Brazil",
			),
		):
			validate_state_registration(record)
		self.assertEqual(record.br_state_registration, "692.015.742.119")

	def test_foreign_records_are_not_validated(self):
		record = new_record(
			doctype="Supplier",
			country="Germany",
			br_state_registration="invalid",
			br_taxpayer_indicator="invalid",
		)
		with patch("brazil_compliance.validators.state_registration.ie.validar") as validate_ie:
			validate_state_registration(record)
		validate_ie.assert_not_called()

	def test_supplier_primary_address_supplies_uf(self):
		supplier = frappe._dict(
			doctype="Supplier",
			name="Brazil Test Supplier",
			supplier_primary_address="Brazil Test Address",
		)
		with (
			patch("brazil_compliance.validators.state_registration.get_default_address") as default_address,
			patch(
				"brazil_compliance.validators.state_registration.frappe.db.get_value",
				return_value="SP",
			) as get_value,
		):
			self.assertEqual(get_state_registration_state(supplier), "SP")
		default_address.assert_not_called()
		get_value.assert_called_once_with("Address", "Brazil Test Address", "state")


class TestStateRegistrationIntegration(IntegrationTestCase):
	def test_customer_quick_entry_formats_registration(self):
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": "Brazil Test Customer",
				"customer_type": "Company",
				"address_line1": "Rua Teste",
				"city": "São Paulo",
				"state": "SP",
				"country": "Brazil",
				"br_state_registration": "692015742119",
				"br_taxpayer_indicator": "1",
			}
		)
		customer.run_method("validate")
		self.assertEqual(customer.br_state_registration, "692.015.742.119")

	def test_supplier_quick_entry_formats_registration(self):
		supplier = frappe.get_doc(
			{
				"doctype": "Supplier",
				"supplier_name": "Brazil Test Supplier",
				"country": "Brazil",
				"address_line1": "Rua Teste",
				"city": "São Paulo",
				"state": "SP",
				"br_state_registration": "692015742119",
				"br_taxpayer_indicator": "2",
			}
		)
		supplier.run_method("validate")
		self.assertEqual(supplier.br_state_registration, "692.015.742.119")

	def test_customer_primary_address_state_is_used(self):
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": "Brazil Test Customer",
				"customer_type": "Company",
			}
		).insert()
		address = frappe.get_doc(
			{
				"doctype": "Address",
				"address_title": "Brazil Test Address",
				"address_line1": "Rua Teste",
				"city": "São Paulo",
				"state": "SP",
				"country": "Brazil",
				"is_primary_address": 1,
				"links": [{"link_doctype": "Customer", "link_name": customer.name}],
			}
		).insert()
		customer.customer_primary_address = address.name
		customer.br_state_registration = "692015742119"
		validate_state_registration(customer)
		self.assertEqual(customer.br_state_registration, "692.015.742.119")

	def test_customer_invalid_registration_is_rejected(self):
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": "Brazil Test Customer",
				"customer_type": "Company",
				"address_line1": "Rua Teste",
				"state": "SP",
				"country": "Brazil",
				"br_state_registration": "692015742118",
			}
		)
		with self.assertRaises(frappe.ValidationError):
			customer.run_method("validate")

	def test_company_uses_its_linked_address(self):
		company = new_record(
			doctype="Company",
			name="Brazil Test Company",
			br_state_registration="692015742119",
		)
		with (
			patch(
				"brazil_compliance.validators.state_registration.get_country",
				return_value="Brazil",
			),
			patch(
				"brazil_compliance.validators.state_registration.get_default_address",
				return_value="Brazil Test Address",
			) as default_address,
			patch("brazil_compliance.validators.state_registration.frappe.db.get_value", return_value="SP"),
		):
			validate_state_registration(company)
		default_address.assert_called_once_with("Company", "Brazil Test Company")
		self.assertEqual(company.br_state_registration, "692.015.742.119")

	def test_validation_hooks_are_registered_for_all_three_doctypes(self):
		from brazil_compliance.hooks import doc_events

		for doctype in ("Company", "Customer", "Supplier"):
			self.assertIn(
				"brazil_compliance.validators.state_registration.validate_state_registration",
				doc_events[doctype]["validate"],
			)
