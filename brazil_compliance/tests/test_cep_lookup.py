from unittest.mock import patch

import frappe
import requests
from frappe.tests import IntegrationTestCase

from brazil_compliance.lookups import SETTINGS, LookupNotFoundError, LookupUnavailableError, set_bootinfo
from brazil_compliance.lookups.cep import lookup_cep

OPENCEP = {
	"cep": "01001-000",
	"logradouro": "Praça da Sé",
	"bairro": "Sé",
	"localidade": "São Paulo",
	"uf": "SP",
	"ibge": "3550308",
}
BRASILAPI = {
	"cep": "01001000",
	"state": "SP",
	"city": "Sao Paulo",
	"neighborhood": "Sé",
	"street": "Praça da Sé",
	"ibge": {"city": None, "state": "35"},
}
ADDRESS = {
	"address_line1": "Praça da Sé",
	"br_neighborhood": "Sé",
	"city": "São Paulo",
	"state": "SP",
	"br_ibge_municipality_code": "3550308",
}


class TestCEPLookup(IntegrationTestCase):
	def setUp(self):
		frappe.cache.delete_keys("br_lookup:")
		self.configure(enabled=1, cep_provider="OpenCEP", cep_fallback="BrasilAPI")

	def configure(self, **values):
		frappe.get_doc(SETTINGS).update(values).save()

	def lookup(self, *answers, cep="01001-000"):
		"""Look up with each provider request answered by the next of `answers`."""
		with (
			patch("brazil_compliance.lookups.cep.get_json", side_effect=answers) as get_json,
			patch("brazil_compliance.lookups.frappe.log_error"),
		):
			try:
				return lookup_cep(cep)
			finally:
				self.urls = [call.args[0] for call in get_json.call_args_list]

	def test_main_provider(self):
		result = self.lookup(OPENCEP)
		self.assertEqual(result["values"], ADDRESS)
		self.assertEqual(result["source"], "OpenCEP")
		self.assertTrue(result["date"])
		self.assertEqual(self.urls, ["https://opencep.com/v1/01001000"])

	def test_fallback_when_the_main_provider_fails_or_has_no_record(self):
		for answer in (
			requests.ConnectionError(),
			requests.Timeout(),
			{"unexpected": 1},
			{**OPENCEP, "uf": 1},
			{**OPENCEP, "logradouro": 1},
			None,
		):
			with self.subTest(answer=answer):
				frappe.cache.delete_keys("br_lookup:")
				result = self.lookup(answer, BRASILAPI)
				self.assertEqual(result["source"], "BrasilAPI")
				# Without an IBGE code, the municipality is found by name and state.
				self.assertEqual(result["values"], ADDRESS)

	def test_result_is_cached(self):
		self.assertEqual(self.lookup(OPENCEP), self.lookup())
		self.assertEqual(self.urls, [])

	def test_cep_of_a_whole_municipality_has_no_street(self):
		answer = {**OPENCEP, "logradouro": "", "bairro": "", "localidade": "Descalvado", "ibge": "3513702"}
		self.assertEqual(
			self.lookup(answer)["values"],
			{"city": "Descalvado", "state": "SP", "br_ibge_municipality_code": "3513702"},
		)

	def test_not_found(self):
		with self.assertRaises(LookupNotFoundError):
			self.lookup({"error": True}, None)

	def test_unavailable(self):
		for answers in ((requests.Timeout(), requests.Timeout()), (requests.Timeout(), None)):
			with self.subTest(answers=answers), self.assertRaises(LookupUnavailableError):
				self.lookup(*answers)

	def test_malformed_answer_of_the_fallback(self):
		with self.assertRaises(LookupUnavailableError):
			self.lookup(None, {**BRASILAPI, "ibge": "3550308"})

	def test_without_fallback(self):
		self.configure(cep_provider="BrasilAPI", cep_fallback="")
		with self.assertRaises(LookupUnavailableError):
			self.lookup(requests.Timeout())
		self.assertEqual(self.urls, ["https://brasilapi.com.br/api/cep/v2/01001000"])

	def test_invalid_cep_is_not_sent(self):
		for cep in ("123", "", "01001-000/../x"):
			with self.subTest(cep=cep), self.assertRaisesRegex(frappe.ValidationError, "8 digits"):
				self.lookup(cep=cep)
			self.assertEqual(self.urls, [])

	def test_disabled(self):
		self.configure(enabled=0)
		with self.assertRaisesRegex(frappe.ValidationError, "disabled"):
			self.lookup()
		self.assertEqual(self.urls, [])
		bootinfo = frappe._dict()
		set_bootinfo(bootinfo)
		self.assertFalse(bootinfo.br_lookups_enabled)

	def test_requires_permission_on_address(self):
		with self.set_user("Guest"), self.assertRaises(frappe.PermissionError):
			self.lookup()
		self.assertEqual(self.urls, [])

	def test_fallback_must_be_another_provider(self):
		with self.assertRaisesRegex(frappe.ValidationError, "different"):
			self.configure(cep_provider="OpenCEP", cep_fallback="OpenCEP")

	def test_found_address_passes_validation(self):
		result = self.lookup(OPENCEP)
		address = frappe.get_doc(
			{
				"doctype": "Address",
				"address_title": frappe.generate_hash(length=8),
				"address_type": "Billing",
				"country": "Brazil",
				"pincode": "01001000",
				**result["values"],
				"br_lookup_source": result["source"],
				"br_lookup_date": result["date"],
			}
		).insert()
		self.assertEqual(address.reload().br_lookup_source, "OpenCEP")
