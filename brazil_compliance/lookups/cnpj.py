"""Registration data of a CNPJ."""

import re
from datetime import date

import frappe
import requests
from erpbrasil.base.fiscal import ie
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import get_datetime

from brazil_compliance.lookups import CACHE_SECONDS, SETTINGS, get_json, run_lookup
from brazil_compliance.lookups.cep import get_address
from brazil_compliance.validators.address import fold, format_cep, normalize_state
from brazil_compliance.validators.phone import accept_found_phone, format_phone
from brazil_compliance.validators.tax_id import is_valid_cnpj, normalize

# Record key: field, for the DocTypes with a lookup.
COMMON_FIELDS = {"legal_name": "br_legal_name", "trade_name": "br_trade_name"}
FIELDS = {
	"Company": {
		**COMMON_FIELDS,
		"email": "email",
		"phone": "phone_no",
		"opening_date": "date_of_establishment",
	},
	"Customer": {
		**COMMON_FIELDS,
		"email": "br_fiscal_email",
		"establishment_type": "br_establishment_type",
		"opening_date": "br_opening_date",
		"registration_status": "br_registration_status",
		"status_date": "br_registration_status_date",
	},
	"Supplier": {**COMMON_FIELDS, "email": "br_fiscal_email"},
}
ESTABLISHMENT_TYPES = ("Matriz", "Filial")
REGISTRATION_STATUSES = ("Ativa", "Suspensa", "Inapta", "Baixada", "Nula")

# Trade names that do not identify the company, without accents and in lowercase.
UNIT_NAME = re.compile(
	r"((direcao|administracao|diretoria|superintendencia|gerencia)( (geral|central|regional))?"
	r"|(matriz|sede|filial|agencia|unidade|loja|escritorio)( (geral|central|regional))?( n?o?\.? ?\d+)?)"
)


def fetch_minha_receita(cnpj: str) -> dict | None:
	data = get_json(f"https://minhareceita.org/{cnpj}")
	if not data:
		return None
	return get_record(
		legal_name=data["razao_social"],
		trade_name=data["nome_fantasia"],
		email=data.get("email"),
		phone=data.get("ddd_telefone_1") or data.get("ddd_telefone_2"),
		status=data["descricao_situacao_cadastral"],
		status_date=data.get("data_situacao_cadastral"),
		establishment_type=data.get("descricao_identificador_matriz_filial"),
		opening_date=data.get("data_inicio_atividade"),
		simples=data.get("opcao_pelo_simples"),
		mei=data.get("opcao_pelo_mei"),
		main_cnae=data["cnae_fiscal"],
		secondary_cnaes=[cnae["codigo"] for cnae in data.get("cnaes_secundarios") or []],
		street_type=data.get("descricao_tipo_de_logradouro"),
		ibge_code=data.get("codigo_municipio_ibge"),
		address=data,
	)


def fetch_opencnpj(cnpj: str) -> dict | None:
	data = get_json(f"https://api.opencnpj.org/{cnpj}")
	if not data:
		return None
	phones = [phone for phone in data.get("telefones") or [] if not phone.get("is_fax")]
	option = {"S": True, "N": False}
	return get_record(
		legal_name=data["razao_social"],
		trade_name=data["nome_fantasia"],
		email=data.get("email"),
		phone=f"{phones[0].get('ddd') or ''}{phones[0].get('numero') or ''}" if phones else None,
		status=data["situacao_cadastral"],
		status_date=data.get("data_situacao_cadastral"),
		establishment_type=data.get("matriz_filial"),
		opening_date=data.get("data_inicio_atividade"),
		simples=option.get(data.get("opcao_simples")),
		mei=option.get(data.get("opcao_mei")),
		main_cnae=data["cnae_principal"],
		secondary_cnaes=data.get("cnaes_secundarios") or [],
		street_type=data.get("tipo_logradouro"),
		ibge_code=None,
		address=data,
	)


PROVIDERS = {"Minha Receita": fetch_minha_receita, "OpenCNPJ": fetch_opencnpj}


def find_state_registration(cnpj: str, uf: str | None) -> str | None:
	"""The active State Registration of `cnpj` in `uf`, or None.

	Never fails: the source has a low limit of requests, and the other data is already found. More than
	one active registration in the state is left for the user to choose.
	"""
	if not uf or frappe.get_cached_doc(SETTINGS).get("state_registration_provider") == "Disabled":
		return None
	cache_key = f"br_lookup:v1:state_registration:{cnpj}"
	registrations = frappe.cache.get_value(cache_key)
	if registrations is None:
		try:
			data = get_json(f"https://publica.cnpj.ws/cnpj/{cnpj}") or {}
			registrations = [
				(row["estado"]["sigla"], row["inscricao_estadual"])
				for row in (data.get("estabelecimento") or {}).get("inscricoes_estaduais") or []
				if row["ativo"] and row["inscricao_estadual"]
			]
		except (requests.RequestException, AttributeError, KeyError, TypeError, ValueError) as error:
			frappe.log_error(
				title="State Registration lookup failed: CNPJ.ws",
				message=f"{type(error).__name__}: {error}",
				defer_insert=True,
			)
			return None
		frappe.cache.set_value(cache_key, registrations, expires_in_sec=CACHE_SECONDS)
	found = [number for state, number in registrations if state == uf]
	return found[0] if len(found) == 1 and is_valid_state_registration(uf, found[0]) else None


def is_valid_state_registration(uf: str, number) -> bool:
	try:
		return bool(ie.validar(uf.lower(), number))
	except (AttributeError, IndexError, TypeError, ValueError):
		# The library fails with some malformed values.
		return False


def get_suggested_name(record: dict) -> str:
	"""Trade name, or the legal name when there is none or it only names a unit, such as `DIRECAO GERAL`."""
	trade_name = record["trade_name"]
	return record["legal_name"] if not trade_name or UNIT_NAME.fullmatch(fold(trade_name)) else trade_name


def clean(value) -> str:
	return " ".join((value or "").split())


def get_record(
	*,
	legal_name,
	trade_name,
	email,
	phone,
	status,
	status_date,
	establishment_type,
	opening_date,
	simples,
	mei,
	main_cnae,
	secondary_cnaes,
	street_type,
	ibge_code,
	address,
) -> dict:
	"""Normalized record. Partners are discarded; `simples` and `mei` are None when unknown."""
	if not clean(legal_name):
		raise ValueError("the provider returned no legal name")
	return {
		"legal_name": clean(legal_name),
		"trade_name": clean(trade_name),
		"email": clean(email).lower(),
		"phone": get_registered_phone(phone),
		"status": clean(status).upper(),
		"registration_status": get_option(status, REGISTRATION_STATUSES),
		"status_date": get_date(status_date),
		"establishment_type": get_option(establishment_type, ESTABLISHMENT_TYPES),
		"opening_date": get_date(opening_date),
		"simples": simples,
		"mei": mei,
		# Providers may send the code as a number, without the leading zero.
		"main_cnae": str(main_cnae or "").zfill(7),
		"secondary_cnaes": [str(code).zfill(7) for code in secondary_cnaes if int(code)],
		"address": get_registered_address(address, street_type, ibge_code),
	}


def get_option(value, options: tuple[str, ...]) -> str:
	"""`value` as one of `options`, whatever its case; empty when it is not one of them."""
	option = clean(value).capitalize()
	return option if option in options else ""


def get_date(value) -> str:
	"""An ISO date, or empty when the provider has none or sends something else."""
	try:
		return date.fromisoformat(value or "").isoformat()
	except ValueError:
		return ""


def get_registered_phone(phone) -> str:
	"""The number in the stored format, or only its digits when it is not a valid one."""
	digits = re.sub(r"\D", "", phone or "")
	if not digits.strip("0"):
		return ""
	return format_phone(digits)[0] or digits


def get_registered_address(data: dict, street_type, ibge_code) -> dict:
	"""Address fields of the registration; empty for an address abroad."""
	if not normalize_state(data.get("uf")) or not data.get("municipio"):
		return {}
	street, number, street_type = clean(data.get("logradouro")), clean(data.get("numero")), clean(street_type)
	# Some registrations repeat the street type inside the street. A repeated number is kept: it cannot be
	# told from a street named with a number, such as RUA 7.
	if street_type and f" {street_type} " not in f" {street} ":
		street = f"{street_type} {street}"
	address = get_address(street, data.get("bairro"), data["municipio"], data["uf"], ibge_code)
	extra = {
		"br_address_number": number,
		"address_line2": clean(data.get("complemento")),
		"pincode": format_cep(data.get("cep")),
	}
	return {**address, **{field: value for field, value in extra.items() if value}, "country": "Brazil"}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=30, seconds=60, ip_based=False, user_based=True)
def lookup_cnpj(cnpj: str, doctype: str) -> dict:
	"""Registration data of `cnpj` as fields of `doctype`, with its source and date.

	Requires permission to create or change `doctype`. A CPF is refused and never sent to a provider.
	"""
	if doctype not in FIELDS:
		frappe.throw(_("CNPJ lookup is not available for {0}").format(_(doctype)))
	if not (frappe.has_permission(doctype, "write") or frappe.has_permission(doctype, "create")):
		raise frappe.PermissionError
	if not is_valid_cnpj(cnpj):
		frappe.throw(_("{0} is not a valid CNPJ").format(frappe.bold(cnpj)), title=_("Invalid CNPJ"))

	result = run_lookup("cnpj", normalize(cnpj), PROVIDERS)
	record = result["values"]
	values = {field: record[key] for key, field in FIELDS[doctype].items() if record.get(key)}
	address = record["address"]
	if phone := record.get("phone"):
		if not format_phone(phone)[0]:
			accept_found_phone(phone)
		if address:
			address = {**address, "phone": phone}
	if doctype == "Company":
		if ibge_code := address.get("br_ibge_municipality_code"):
			values["br_ibge_municipality_code"] = ibge_code
		if registration := find_state_registration(normalize(cnpj), address.get("state")):
			values["br_state_registration"] = registration
	cnaes, labels = get_cnaes(record["main_cnae"], record["secondary_cnaes"])
	return {
		"values": {**values, **cnaes},
		"labels": labels,
		"source": result["source"],
		"date": result["date"],
		"name": get_suggested_name(record),
		"status": record["status"],
		"active": record["status"] == "ATIVA",
		"simples": record["simples"],
		"mei": record["mei"],
		"address": address,
	}


def get_cnaes(main: str, secondary: list[str]) -> tuple[dict, dict]:
	"""CNAE fields and their labels, a list for the secondary ones, only with codes in BR CNAE and without repetition."""
	titles = dict(
		frappe.get_all(
			"BR CNAE", filters={"name": ["in", [main, *secondary]]}, fields=["name", "title"], as_list=True
		)
	)
	values, labels = {}, {}
	if main in titles:
		values["br_main_cnae"] = main
		labels["br_main_cnae"] = titles[main]
	codes = [code for code in dict.fromkeys(secondary) if code in titles and code != main]
	if not secondary:
		# Lets the user clear an outdated list.
		values["br_secondary_cnaes"] = []
		labels["br_secondary_cnaes"] = _("None")
	elif codes:
		values["br_secondary_cnaes"] = [{"cnae": code} for code in codes]
		labels["br_secondary_cnaes"] = [titles[code] for code in codes]
	return values, labels


def clear_outdated_lookup(doc, method=None):
	"""`validate` hook for Company, Customer and Supplier.

	The source and date of a lookup describe the CNPJ looked up, so they do not survive a change of tax ID.
	"""
	before = doc.get_doc_before_save()
	if not before or not doc.get("br_lookup_date") or normalize(before.tax_id) == normalize(doc.tax_id):
		return
	if before.br_lookup_date and get_datetime(before.br_lookup_date) == get_datetime(doc.br_lookup_date):
		doc.br_lookup_source = doc.br_lookup_date = None
