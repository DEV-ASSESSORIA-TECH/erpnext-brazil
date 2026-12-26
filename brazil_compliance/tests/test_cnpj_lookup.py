from unittest.mock import patch

import frappe
import requests
from frappe.tests import IntegrationTestCase

from brazil_compliance.lookups import SETTINGS, LookupNotFoundError, LookupUnavailableError
from brazil_compliance.lookups.cnpj import get_suggested_name, lookup_cnpj
from brazil_compliance.validators.cnpj_registration import FIELDS as REGISTRATION_FIELDS

CNPJ = "12.ABC.345/01DE-35"
ADDRESS = {
	"cep": "01311902",
	"bairro": "BELA VISTA",
	"numero": "37",
	"municipio": "SAO PAULO",
	"uf": "SP",
	"logradouro": "PAULISTA 37",
	"complemento": "ANDAR  4",
}
MINHA_RECEITA = {
	**ADDRESS,
	"razao_social": "EMPRESA DE TESTE LTDA",
	"nome_fantasia": "TESTE",
	"email": None,
	"descricao_situacao_cadastral": "ATIVA",
	"data_situacao_cadastral": "2005-11-03",
	"descricao_identificador_matriz_filial": "MATRIZ",
	"data_inicio_atividade": "1966-08-01",
	"opcao_pelo_simples": True,
	"opcao_pelo_mei": None,
	# Codes sent as numbers lose the leading zero.
	"cnae_fiscal": 113000,
	"cnaes_secundarios": [
		{"codigo": 6920601},
		{"codigo": 6920601},
		{"codigo": 113000},
		{"codigo": 8888888},
	],
	"descricao_tipo_de_logradouro": "AVENIDA",
	"codigo_municipio_ibge": 3550308,
	# Mobile number from before the ninth digit.
	"ddd_telefone_1": "1198765432",
	"qsa": [{"nome_socio": "PESSOA DE TESTE"}],
}
OPENCNPJ = {
	**ADDRESS,
	"razao_social": "EMPRESA DE TESTE LTDA",
	"nome_fantasia": "",
	"email": "CONTATO@EXEMPLO.COM.BR",
	"situacao_cadastral": "Baixada",
	"data_situacao_cadastral": "2020-01-31",
	"matriz_filial": "Filial",
	"data_inicio_atividade": "",
	"opcao_simples": "N",
	"opcao_mei": "",
	"cnae_principal": "0113000",
	"cnaes_secundarios": [],
	"tipo_logradouro": "AVENIDA",
	"telefones": [
		{"ddd": "11", "numero": "30000001", "is_fax": True},
		{"ddd": "11", "numero": "30000000", "is_fax": False},
	],
}
CNPJ_WS = {
	"estabelecimento": {
		"inscricoes_estaduais": [
			{"inscricao_estadual": "692015742119", "ativo": True, "estado": {"sigla": "SP"}},
			{"inscricao_estadual": "110042490114", "ativo": False, "estado": {"sigla": "SP"}},
			{"inscricao_estadual": "78890169", "ativo": True, "estado": {"sigla": "RJ"}},
		]
	}
}
FOUND_ADDRESS = {
	"address_line1": "AVENIDA PAULISTA 37",
	"br_address_number": "37",
	"address_line2": "ANDAR 4",
	"br_neighborhood": "BELA VISTA",
	"city": "São Paulo",
	"state": "SP",
	"br_ibge_municipality_code": "3550308",
	"pincode": "01311-902",
	"country": "Brazil",
}


class TestCNPJLookup(IntegrationTestCase):
	def setUp(self):
		frappe.cache.delete_keys("br_lookup:")
		frappe.get_doc(SETTINGS).update(
			{
				"enabled": 1,
				"cnpj_provider": "Minha Receita",
				"cnpj_fallback": "OpenCNPJ",
				"state_registration_provider": "Disabled",
			}
		).save()

	def lookup(self, *answers, cnpj=CNPJ, doctype="Customer"):
		"""Look up with each provider request answered by the next of `answers`."""
		with (
			patch("brazil_compliance.lookups.cnpj.get_json", side_effect=answers) as get_json,
			patch("brazil_compliance.lookups.frappe.log_error"),
		):
			try:
				return lookup_cnpj(cnpj, doctype)
			finally:
				self.urls = [call.args[0] for call in get_json.call_args_list]

	def test_main_provider(self):
		result = self.lookup(MINHA_RECEITA)
		self.assertEqual(
			result["values"],
			{
				"br_legal_name": "EMPRESA DE TESTE LTDA",
				"br_trade_name": "TESTE",
				"br_establishment_type": "Matriz",
				"br_opening_date": "1966-08-01",
				"br_registration_status": "Ativa",
				"br_registration_status_date": "2005-11-03",
				"br_main_cnae": "0113000",
				"br_secondary_cnaes": [{"cnae": "6920601"}],
			},
		)
		self.assertEqual(result["labels"]["br_secondary_cnaes"], ["6920-6/01 - ATIVIDADES DE CONTABILIDADE"])
		self.assertEqual(result["address"], {**FOUND_ADDRESS, "phone": "+55 11 99876-5432"})
		self.assertEqual(
			(result["source"], result["status"], result["active"], result["simples"], result["mei"]),
			("Minha Receita", "ATIVA", True, True, None),
		)
		self.assertEqual(self.urls, ["https://minhareceita.org/12ABC34501DE35"])
		self.assertNotIn("PESSOA DE TESTE", frappe.as_json(result))

	def test_fallback(self):
		for answer in (requests.Timeout(), {"unexpected": 1}, None):
			with self.subTest(answer=answer):
				frappe.cache.delete_keys("br_lookup:")
				result = self.lookup(answer, OPENCNPJ, doctype="Supplier")
				self.assertEqual(result["source"], "OpenCNPJ")
				self.assertEqual(
					result["values"],
					{
						"br_legal_name": "EMPRESA DE TESTE LTDA",
						"br_fiscal_email": "contato@exemplo.com.br",
						"br_main_cnae": "0113000",
						"br_secondary_cnaes": [],
					},
				)
				self.assertEqual(result["address"], {**FOUND_ADDRESS, "phone": "+55 11 3000-0000"})
				self.assertEqual(
					(result["status"], result["active"], result["simples"], result["mei"]),
					("BAIXADA", False, False, None),
				)

	def test_registration_of_a_branch(self):
		values = self.lookup(None, OPENCNPJ)["values"]
		self.assertEqual(
			{field: values.get(field) for field in REGISTRATION_FIELDS},
			{
				"br_establishment_type": "Filial",
				"br_head_office": None,
				"br_opening_date": None,
				"br_registration_status": "Baixada",
				"br_registration_status_date": "2020-01-31",
			},
		)

	def test_unknown_registration_values_are_ignored(self):
		answer = {
			**MINHA_RECEITA,
			"descricao_situacao_cadastral": "OUTRA",
			"data_situacao_cadastral": "0000-00-00",
			"descricao_identificador_matriz_filial": None,
		}
		result = self.lookup(answer)
		self.assertEqual(result["status"], "OUTRA")
		self.assertEqual(set(REGISTRATION_FIELDS) & set(result["values"]), {"br_opening_date"})

	def test_company_fields(self):
		values = self.lookup(None, OPENCNPJ, doctype="Company")["values"]
		self.assertEqual(values["email"], "contato@exemplo.com.br")
		self.assertEqual(values["phone_no"], "+55 11 3000-0000")
		self.assertEqual(values["br_ibge_municipality_code"], "3550308")
		self.assertNotIn("br_fiscal_email", values)
		self.assertNotIn("br_state_registration", values)

	def enable_state_registration(self):
		frappe.get_doc(SETTINGS).update({"state_registration_provider": "CNPJ.ws"}).save()

	def test_company_opening_date_and_state_registration(self):
		self.enable_state_registration()
		values = self.lookup(MINHA_RECEITA, CNPJ_WS, doctype="Company")["values"]
		self.assertEqual(values["date_of_establishment"], "1966-08-01")
		self.assertEqual(values["br_state_registration"], "692015742119")
		self.assertEqual(self.urls[-1], "https://publica.cnpj.ws/cnpj/12ABC34501DE35")

	def test_suggested_name(self):
		for trade_name, expected in (
			("PADARIA PAO QUENTE", "PADARIA PAO QUENTE"),
			("LOJA DO ZE", "LOJA DO ZE"),
			("SEDE NOVA MODAS", "SEDE NOVA MODAS"),
			("", "TESTE LTDA"),
			("DIRECAO GERAL", "TESTE LTDA"),
			("Direção Geral", "TESTE LTDA"),
			("MATRIZ", "TESTE LTDA"),
			("FILIAL 12", "TESTE LTDA"),
			("LOJA Nº 3", "TESTE LTDA"),
		):
			with self.subTest(trade_name=trade_name):
				record = {"trade_name": trade_name, "legal_name": "TESTE LTDA"}
				self.assertEqual(get_suggested_name(record), expected)

	def test_state_registration_is_only_for_the_company(self):
		self.enable_state_registration()
		self.assertNotIn("br_state_registration", self.lookup(MINHA_RECEITA)["values"])
		self.assertEqual(len(self.urls), 1)

	def test_state_registration_failure_keeps_the_other_data(self):
		self.enable_state_registration()
		for answer in (requests.HTTPError("429"), {"estabelecimento": {"inscricoes_estaduais": [{}]}}):
			frappe.cache.delete_keys("br_lookup:")
			values = self.lookup(MINHA_RECEITA, answer, doctype="Company")["values"]
			self.assertEqual(values["br_legal_name"], "EMPRESA DE TESTE LTDA")
			self.assertNotIn("br_state_registration", values)

	def test_malformed_state_registration_is_ignored(self):
		self.enable_state_registration()
		for number in (None, "", " ", "-", "ISENTO", 692015742119, []):
			with self.subTest(number=number):
				frappe.cache.delete_keys("br_lookup:")
				row = {"inscricao_estadual": number, "ativo": True, "estado": {"sigla": "SP"}}
				answer = {"estabelecimento": {"inscricoes_estaduais": [row]}}
				values = self.lookup(MINHA_RECEITA, answer, doctype="Company")["values"]
				self.assertEqual(values["br_legal_name"], "EMPRESA DE TESTE LTDA")
				self.assertNotIn("br_state_registration", values)

	def test_two_active_state_registrations_are_not_chosen(self):
		self.enable_state_registration()
		row = CNPJ_WS["estabelecimento"]["inscricoes_estaduais"][0]
		answer = {"estabelecimento": {"inscricoes_estaduais": [row, row]}}
		values = self.lookup(MINHA_RECEITA, answer, doctype="Company")["values"]
		self.assertNotIn("br_state_registration", values)

	def test_disabled_state_registration_provider_is_not_called(self):
		self.lookup(MINHA_RECEITA, doctype="Company")
		self.assertEqual(self.urls, ["https://minhareceita.org/12ABC34501DE35"])

	def test_every_field_found_exists(self):
		for doctype in ("Company", "Customer", "Supplier"):
			frappe.cache.delete_keys("br_lookup:")
			meta = frappe.get_meta(doctype)
			for field in self.lookup({**MINHA_RECEITA, "email": "a@exemplo.com.br"}, doctype=doctype)[
				"values"
			]:
				self.assertTrue(meta.has_field(field), f"{doctype}.{field}")

	def test_street_keeps_its_type_once(self):
		answer = {
			**MINHA_RECEITA,
			"logradouro": "SAUN QUADRA 5 BLOCO B",
			"descricao_tipo_de_logradouro": "QUADRA",
			"numero": "SN",
		}
		address = self.lookup(answer)["address"]
		self.assertEqual(address["address_line1"], "SAUN QUADRA 5 BLOCO B")
		self.assertEqual(address["br_address_number"], "SN")

	def test_compound_street_type_is_not_repeated(self):
		answer = {
			**MINHA_RECEITA,
			"logradouro": "ESTRADA MUNICIPAL DO CAMPO",
			"descricao_tipo_de_logradouro": "ESTRADA MUNICIPAL",
		}
		self.assertEqual(self.lookup(answer)["address"]["address_line1"], "ESTRADA MUNICIPAL DO CAMPO")

	def test_secondary_cnaes_missing_from_the_table_do_not_clear_the_list(self):
		values = self.lookup({**MINHA_RECEITA, "cnaes_secundarios": [{"codigo": 8888888}]})["values"]
		self.assertNotIn("br_secondary_cnaes", values)

	def test_zero_means_no_secondary_cnae(self):
		values = self.lookup({**MINHA_RECEITA, "cnaes_secundarios": [{"codigo": 0}]})["values"]
		self.assertEqual(values["br_secondary_cnaes"], [])

	def test_changing_the_tax_id_clears_the_source(self):
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": frappe.generate_hash(length=8),
				"tax_id": CNPJ,
				"br_lookup_source": "Minha Receita",
				"br_lookup_date": "2026-12-22 10:00:00",
			}
		).insert()
		customer.tax_id = "12ABC34501DE35"
		customer.save()
		self.assertEqual(customer.br_lookup_source, "Minha Receita")
		customer.tax_id = "19.131.243/0001-97"
		customer.br_lookup_date = "2026-12-22 11:00:00"
		customer.save()
		self.assertEqual(customer.br_lookup_source, "Minha Receita")
		customer.tax_id = CNPJ
		customer.save()
		self.assertFalse(customer.br_lookup_source or customer.br_lookup_date)

	def test_invalid_phone_found_is_kept_when_saved(self):
		phone = self.lookup({**MINHA_RECEITA, "ddd_telefone_1": "1100 12345"})["address"]["phone"]
		self.assertEqual(phone, "110012345")
		address = {
			"doctype": "Address",
			"address_title": frappe.generate_hash(length=8),
			"address_type": "Billing",
			**FOUND_ADDRESS,
		}
		self.assertEqual(frappe.get_doc({**address, "phone": phone}).insert().phone, phone)
		with self.assertRaisesRegex(frappe.ValidationError, "valid Brazilian phone"):
			frappe.get_doc({**address, "phone": "110012346"}).insert()

	def test_empty_phones_are_ignored(self):
		for phone in (None, "", "0", "00 00000000"):
			with self.subTest(phone=phone):
				frappe.cache.delete_keys("br_lookup:")
				result = self.lookup({**MINHA_RECEITA, "ddd_telefone_1": phone}, doctype="Company")
				self.assertNotIn("phone_no", result["values"])
				self.assertNotIn("phone", result["address"])

	def test_address_abroad_is_ignored(self):
		result = self.lookup({**MINHA_RECEITA, "uf": "EX", "municipio": "EXTERIOR"})
		self.assertEqual(result["address"], {})
		self.assertEqual(result["values"]["br_legal_name"], "EMPRESA DE TESTE LTDA")

	def test_only_a_valid_cnpj_is_sent(self):
		for value in ("529.982.247-25", "12.ABC.345/01DE-36", "", "123"):
			with self.subTest(value=value), self.assertRaisesRegex(frappe.ValidationError, "valid CNPJ"):
				self.lookup(cnpj=value)
			self.assertEqual(self.urls, [])

	def test_not_found_and_unavailable(self):
		with self.assertRaises(LookupNotFoundError):
			self.lookup(None, None)
		with self.assertRaises(LookupUnavailableError):
			self.lookup(requests.Timeout(), None)

	def test_requires_permission_on_the_doctype(self):
		with self.set_user("Guest"), self.assertRaises(frappe.PermissionError):
			self.lookup()
		with self.assertRaises(frappe.ValidationError):
			self.lookup(doctype="User")
		self.assertEqual(self.urls, [])

	def test_site_without_a_saved_cnpj_provider_uses_the_default(self):
		frappe.db.set_single_value(SETTINGS, "cnpj_provider", None)
		self.assertEqual(self.lookup(MINHA_RECEITA)["source"], "Minha Receita")

	def test_found_data_is_accepted_by_the_forms(self):
		result = self.lookup({**MINHA_RECEITA, "email": "a@exemplo.com.br"})
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": frappe.generate_hash(length=8),
				"tax_id": CNPJ,
				**result["values"],
				"br_lookup_source": result["source"],
				"br_lookup_date": result["date"],
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "Address",
				"address_title": customer.name,
				"address_type": "Billing",
				"links": [{"link_doctype": "Customer", "link_name": customer.name}],
				**result["address"],
			}
		).insert()
		customer.reload().save()
		self.assertEqual(customer.br_lookup_source, "Minha Receita")
