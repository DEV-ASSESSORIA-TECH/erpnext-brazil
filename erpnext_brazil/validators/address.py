"""Brazilian addresses: UF, CEP and IBGE municipality code."""

import re
import unicodedata

import frappe
from frappe import _

# UF: (IBGE code, name)
STATES = {
	"RO": ("11", "Rondônia"),
	"AC": ("12", "Acre"),
	"AM": ("13", "Amazonas"),
	"RR": ("14", "Roraima"),
	"PA": ("15", "Pará"),
	"AP": ("16", "Amapá"),
	"TO": ("17", "Tocantins"),
	"MA": ("21", "Maranhão"),
	"PI": ("22", "Piauí"),
	"CE": ("23", "Ceará"),
	"RN": ("24", "Rio Grande do Norte"),
	"PB": ("25", "Paraíba"),
	"PE": ("26", "Pernambuco"),
	"AL": ("27", "Alagoas"),
	"SE": ("28", "Sergipe"),
	"BA": ("29", "Bahia"),
	"MG": ("31", "Minas Gerais"),
	"ES": ("32", "Espírito Santo"),
	"RJ": ("33", "Rio de Janeiro"),
	"SP": ("35", "São Paulo"),
	"PR": ("41", "Paraná"),
	"SC": ("42", "Santa Catarina"),
	"RS": ("43", "Rio Grande do Sul"),
	"MS": ("50", "Mato Grosso do Sul"),
	"MT": ("51", "Mato Grosso"),
	"GO": ("52", "Goiás"),
	"DF": ("53", "Distrito Federal"),
}

UF_BY_IBGE_CODE = {code: uf for uf, (code, _name) in STATES.items()}

# Characters people type inside a CEP or an IBGE code.
SEPARATORS = re.compile(r"[\s.-]")
CEP_PATTERN = re.compile(r"\d{8}")
IBGE_MUNICIPALITY_PATTERN = re.compile(r"\d{7}")


def fold(value: str) -> str:
	"""Lowercase without accents: `São Paulo` -> `sao paulo`."""
	decomposed = unicodedata.normalize("NFKD", value.strip())
	return " ".join("".join(c for c in decomposed if not unicodedata.combining(c)).casefold().split())


UF_BY_NAME = {fold(name): uf for uf, (_code, name) in STATES.items()}


def normalize_state(value: str) -> str | None:
	"""The UF for a UF or a state name, in any case and with or without accents; None if unknown."""
	uf = (value or "").strip().upper()
	if uf in STATES:
		return uf
	return UF_BY_NAME.get(fold(value or ""))


def format_cep(value: str) -> str | None:
	"""`01310100` or `01.310-100` -> `01310-100`; None if it does not have 8 digits."""
	cep = SEPARATORS.sub("", value or "")
	if not CEP_PATTERN.fullmatch(cep):
		return None
	return f"{cep[:5]}-{cep[5:]}"


def normalize_ibge_municipality_code(value: str) -> str | None:
	"""The 7-digit code if its first 2 digits are a UF; None otherwise."""
	code = SEPARATORS.sub("", value or "")
	if not IBGE_MUNICIPALITY_PATTERN.fullmatch(code) or code[:2] not in UF_BY_IBGE_CODE:
		return None
	return code


def validate_ibge_municipality_code(doc, uf: str | None = None, city: str | None = None) -> None:
	"""Normalize the IBGE code and check its municipality and optional state and city."""
	if not doc.get("br_ibge_municipality_code"):
		return
	code = normalize_ibge_municipality_code(doc.br_ibge_municipality_code)
	if not code:
		frappe.throw(
			_("{0} is not a valid IBGE municipality code").format(frappe.bold(doc.br_ibge_municipality_code)),
			title=_("Invalid IBGE Municipality Code"),
		)
	municipality = frappe.db.get_value("BR Municipality", code, ["municipality_name", "state"], as_dict=True)
	if not municipality:
		frappe.throw(
			_("IBGE municipality code {0} does not exist in the municipality catalog").format(
				frappe.bold(code)
			),
			title=_("Invalid IBGE Municipality Code"),
		)
	if uf and municipality.state != uf:
		frappe.throw(
			_("IBGE municipality code {0} belongs to {1}, not to {2}").format(
				frappe.bold(code), municipality.state, uf
			),
			title=_("Invalid IBGE Municipality Code"),
		)
	normalized_city = fold(city or "")
	if normalized_city and normalized_city != fold(municipality.municipality_name):
		frappe.throw(
			_("City {0} does not match IBGE municipality {1}").format(
				frappe.bold(city), frappe.bold(municipality.municipality_name)
			),
			title=_("Invalid IBGE Municipality Code"),
		)
	doc.br_ibge_municipality_code = code


def find_ibge_municipality_code(uf: str | None, city: str | None) -> str | None:
	"""Code of the municipality with this name in the state, whatever its case and accents."""
	if not uf or not city:
		return None
	name = fold(city)
	for municipality in frappe.get_all(
		"BR Municipality", filters={"state": uf}, fields=["name", "municipality_name"], limit=0
	):
		if fold(municipality.municipality_name) == name:
			return municipality.name
	return None


def validate_address(doc, method=None):
	"""`validate` hook for Address. Applies only to addresses in Brazil; empty fields are not checked,
	but the IBGE code is filled in from the state and city."""
	if doc.get("country") != "Brazil":
		return

	if doc.get("state"):
		uf = normalize_state(doc.state)
		if not uf:
			frappe.throw(
				_("{0} is not a Brazilian state").format(frappe.bold(doc.state)), title=_("Invalid State")
			)
		doc.state = uf

	if doc.get("pincode"):
		cep = format_cep(doc.pincode)
		if not cep:
			frappe.throw(
				_("{0} is not a valid CEP: it must have 8 digits").format(frappe.bold(doc.pincode)),
				title=_("Invalid CEP"),
			)
		doc.pincode = cep

	if not doc.get("br_ibge_municipality_code"):
		doc.br_ibge_municipality_code = find_ibge_municipality_code(doc.get("state"), doc.get("city"))
	validate_ibge_municipality_code(doc, doc.get("state"), doc.get("city"))
