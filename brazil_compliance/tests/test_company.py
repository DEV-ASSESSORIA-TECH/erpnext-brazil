import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.simples_nacional import ME_EPP, MEI, NOT_OPTED, situation_from_crt
from brazil_compliance.validators.company import validate_company

CRT_SIMPLES = "1 - Simples Nacional"
CRT_SUBLIMIT = "2 - Simples Nacional - excesso de sublimite de receita bruta"
CRT_NORMAL = "3 - Regime Normal"
CRT_MEI = "4 - Simples Nacional - Microempreendedor Individual (MEI)"


class TestSimplesNacionalSituation(UnitTestCase):
	def test_situation_from_crt(self):
		cases = {
			CRT_SIMPLES: (ME_EPP, True, True),
			CRT_SUBLIMIT: (ME_EPP, True, False),
			CRT_NORMAL: (NOT_OPTED, False, False),
			CRT_MEI: (MEI, True, True),
		}
		for crt, expected in cases.items():
			situation = situation_from_crt(crt)
			self.assertEqual(
				(situation.option, situation.federal_taxes_in_simples, situation.iss_in_simples),
				expected,
				crt,
			)

	def test_without_crt(self):
		for crt in ("", None, "9 - Unknown"):
			self.assertIsNone(situation_from_crt(crt))


def new_company(**values):
	return frappe.get_doc(
		{"doctype": "Company", "company_name": "Brazil Test Company", "country": "Brazil", **values}
	)


class TestCompanyValidation(IntegrationTestCase):
	def test_simples_nacional_crt_sets_the_regime(self):
		for crt in (CRT_SIMPLES, CRT_SUBLIMIT, CRT_MEI):
			company = new_company(br_crt=crt, br_tax_regime="Lucro Real")
			validate_company(company)
			self.assertEqual(company.br_tax_regime, "Simples Nacional")

	def test_normal_crt_requires_presumido_or_real(self):
		for regime in ("", "Simples Nacional"):
			with self.subTest(regime=regime), self.assertRaises(frappe.ValidationError):
				validate_company(new_company(br_crt=CRT_NORMAL, br_tax_regime=regime))

		for regime in ("Lucro Presumido", "Lucro Real"):
			company = new_company(br_crt=CRT_NORMAL, br_tax_regime=regime)
			validate_company(company)
			self.assertEqual(company.br_tax_regime, regime)

	def test_ibge_municipality_code(self):
		company = new_company(br_ibge_municipality_code="355.030-8")
		validate_company(company)
		self.assertEqual(company.br_ibge_municipality_code, "3550308")

		with self.assertRaises(frappe.ValidationError):
			validate_company(new_company(br_ibge_municipality_code="12345"))

		with self.assertRaises(frappe.ValidationError):
			validate_company(new_company(br_ibge_municipality_code="3599999"))

	def test_foreign_company_is_not_checked(self):
		company = new_company(country="Italy", br_crt=CRT_NORMAL, br_ibge_municipality_code="12345")
		validate_company(company)
		self.assertEqual(company.br_ibge_municipality_code, "12345")

	def test_hook_runs_on_validate(self):
		company = new_company(abbr="BTC", default_currency="BRL", br_crt=CRT_NORMAL)
		with self.assertRaisesRegex(frappe.ValidationError, "Lucro Presumido or Lucro Real"):
			company.run_method("validate")
