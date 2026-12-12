from frappe.tests import UnitTestCase

from erpnext_brazil.validators.tax_id import (
	format_tax_id,
	is_valid_cnpj,
	is_valid_cpf,
	looks_brazilian,
	normalize,
)

# Check digits computed with the public algorithms; the alphanumeric CNPJ is the Receita Federal example.
VALID_CPF = "529.982.247-25"
VALID_CNPJ = "11.222.333/0001-81"
VALID_ALPHANUMERIC_CNPJ = "12.ABC.345/01DE-35"


class TestTaxId(UnitTestCase):
	def test_normalize(self):
		self.assertEqual(normalize(" 12.abc.345/01de-35 "), "12ABC34501DE35")
		self.assertEqual(normalize(None), "")

	def test_cpf(self):
		self.assertTrue(is_valid_cpf(VALID_CPF))
		self.assertTrue(is_valid_cpf("52998224725"))
		self.assertFalse(is_valid_cpf("529.982.247-24"))
		self.assertFalse(is_valid_cpf("111.111.111-11"))
		self.assertFalse(is_valid_cpf("5299822472"))
		self.assertFalse(is_valid_cpf("52998224A25"))

	def test_numeric_cnpj(self):
		self.assertTrue(is_valid_cnpj(VALID_CNPJ))
		self.assertTrue(is_valid_cnpj("11222333000181"))
		self.assertFalse(is_valid_cnpj("11.222.333/0001-82"))
		self.assertFalse(is_valid_cnpj("00.000.000/0000-00"))

	def test_alphanumeric_cnpj(self):
		self.assertTrue(is_valid_cnpj(VALID_ALPHANUMERIC_CNPJ))
		self.assertTrue(is_valid_cnpj("12abc34501de35"))
		self.assertFalse(is_valid_cnpj("12.ABC.345/01DE-36"))
		# Check digits are always numeric.
		self.assertFalse(is_valid_cnpj("12ABC34501DE3A"))

	def test_format(self):
		self.assertEqual(format_tax_id("52998224725"), VALID_CPF)
		self.assertEqual(format_tax_id("11222333000181"), VALID_CNPJ)
		self.assertEqual(format_tax_id("12abc34501de35"), VALID_ALPHANUMERIC_CNPJ)
		self.assertEqual(format_tax_id("DE123456789"), "DE123456789")

	def test_looks_brazilian(self):
		self.assertTrue(looks_brazilian("529.982.247-24"))
		self.assertTrue(looks_brazilian("12.ABC.345/01DE-36"))
		self.assertFalse(looks_brazilian("GB123456789"))
		self.assertFalse(looks_brazilian("12-3456789"))
