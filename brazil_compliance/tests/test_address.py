import frappe
from frappe.contacts.doctype.address.address import get_address_display
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.validators.address import (
	STATES,
	format_cep,
	normalize_ibge_municipality_code,
	normalize_state,
)

# São Paulo, SP
SAO_PAULO = "3550308"


class TestAddressRules(UnitTestCase):
	def test_all_states(self):
		self.assertEqual(len(STATES), 27)
		self.assertEqual(len({code for code, _name in STATES.values()}), 27)

	def test_normalize_state(self):
		for typed in ("SP", "sp", " Sp ", "São Paulo", "sao paulo", "SAO  PAULO"):
			self.assertEqual(normalize_state(typed), "SP")
		self.assertEqual(normalize_state("Distrito Federal"), "DF")
		for typed in ("XX", "California", "", None):
			self.assertIsNone(normalize_state(typed))

	def test_format_cep(self):
		for typed in ("01310100", "01310-100", "01.310-100", " 01310 100 "):
			self.assertEqual(format_cep(typed), "01310-100")
		for typed in ("0131010", "013101000", "01310-10A", "", None):
			self.assertIsNone(format_cep(typed))

	def test_ibge_municipality_code(self):
		self.assertEqual(normalize_ibge_municipality_code(SAO_PAULO), SAO_PAULO)
		self.assertEqual(normalize_ibge_municipality_code("355.030-8"), SAO_PAULO)
		# 6 digits, 8 digits, letters and a first pair that is no UF (10, 99).
		for typed in ("355030", "35503080", "35503A8", "1000000", "9900000", "", None):
			self.assertIsNone(normalize_ibge_municipality_code(typed))


def new_address(**values):
	return frappe.get_doc(
		{
			"doctype": "Address",
			"address_title": "Brazil Test Address",
			"address_line1": "Avenida Paulista",
			"city": "São Paulo",
			"country": "Brazil",
			**values,
		}
	)


class TestAddressValidation(IntegrationTestCase):
	def test_brazilian_address_is_normalized(self):
		address = new_address(state="são paulo", pincode="01310100", br_ibge_municipality_code="355.030-8")
		address.run_method("validate")
		self.assertEqual(address.state, "SP")
		self.assertEqual(address.pincode, "01310-100")
		self.assertEqual(address.br_ibge_municipality_code, SAO_PAULO)

	def test_invalid_values_are_rejected(self):
		for values in (
			{"state": "California"},
			{"pincode": "1234"},
			{"br_ibge_municipality_code": "9900000"},
			# The code belongs to SP.
			{"state": "RJ", "br_ibge_municipality_code": SAO_PAULO},
			{"br_ibge_municipality_code": "3599999"},
			{"city": "Campinas", "br_ibge_municipality_code": SAO_PAULO},
		):
			with self.subTest(values=values), self.assertRaises(frappe.ValidationError):
				new_address(**values).run_method("validate")

	def test_municipality_name_ignores_accents_case_and_extra_spaces(self):
		address = new_address(city="  sao   PAULO ", br_ibge_municipality_code=SAO_PAULO)
		address.run_method("validate")
		self.assertEqual(address.br_ibge_municipality_code, SAO_PAULO)

	def test_empty_city_is_not_rejected(self):
		new_address(city="   ", br_ibge_municipality_code=SAO_PAULO).run_method("validate")

	def test_empty_fields_are_accepted(self):
		new_address().run_method("validate")

	def test_foreign_address_is_not_checked(self):
		address = new_address(country="Italy", state="Lazio", pincode="00184")
		address.run_method("validate")
		self.assertEqual((address.state, address.pincode), ("Lazio", "00184"))

	def test_brazilian_template(self):
		address = new_address(
			br_address_number="1000",
			address_line2="Conjunto 12",
			br_neighborhood="Bela Vista",
			state="SP",
			pincode="01310-100",
		)
		display = get_address_display(address.as_dict())
		self.assertIn("Avenida Paulista, 1000 - Conjunto 12<br>", display)
		self.assertIn("Bela Vista<br>", display)
		self.assertIn("São Paulo - SP<br>", display)
		self.assertIn("CEP 01310-100<br>", display)
