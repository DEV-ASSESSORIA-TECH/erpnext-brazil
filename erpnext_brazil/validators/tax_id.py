"""CPF and CNPJ: normalization, check digits, formatting and validation of `tax_id`.

CNPJ accepts the alphanumeric format: 12 characters in [0-9A-Z] followed by 2 numeric check digits.
Each character is worth its ASCII code minus 48, so digits keep their value and letters go from 17 to 42.
"""

import re

import frappe
from frappe import _

CNPJ_WEIGHTS = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)

# Characters people type between the parts of a CPF or CNPJ.
SEPARATORS = re.compile(r"[\s./-]")
CPF_PATTERN = re.compile(r"\d{11}")
CNPJ_PATTERN = re.compile(r"[0-9A-Z]{12}\d{2}")

# DocType -> field holding the country that makes the tax ID Brazilian, or None when there is none.
COUNTRY_FIELDS = {"Company": "country", "Supplier": "country", "Customer": None}


def normalize(value: str) -> str:
	"""Remove separators and uppercase letters: `12.abc.345/01de-35` -> `12ABC34501DE35`."""
	return SEPARATORS.sub("", value or "").upper()


def check_digit(base: str, weights: tuple[int, ...]) -> int:
	total = sum((ord(character) - 48) * weight for character, weight in zip(base, weights, strict=True))
	remainder = total % 11
	return 0 if remainder < 2 else 11 - remainder


def is_valid_cpf(value: str) -> bool:
	cpf = normalize(value)
	if not CPF_PATTERN.fullmatch(cpf) or len(set(cpf)) == 1:
		return False
	first = check_digit(cpf[:9], tuple(range(10, 1, -1)))
	second = check_digit(cpf[:10], tuple(range(11, 1, -1)))
	return cpf[9:] == f"{first}{second}"


def is_valid_cnpj(value: str) -> bool:
	cnpj = normalize(value)
	if not CNPJ_PATTERN.fullmatch(cnpj) or len(set(cnpj)) == 1:
		return False
	first = check_digit(cnpj[:12], CNPJ_WEIGHTS[1:])
	second = check_digit(cnpj[:13], CNPJ_WEIGHTS)
	return cnpj[12:] == f"{first}{second}"


def format_tax_id(value: str) -> str:
	"""Format a valid CPF (`000.000.000-00`) or CNPJ (`00.000.000/0000-00`). Return other values unchanged."""
	normalized = normalize(value)
	if is_valid_cpf(normalized):
		return f"{normalized[:3]}.{normalized[3:6]}.{normalized[6:9]}-{normalized[9:]}"
	if is_valid_cnpj(normalized):
		return f"{normalized[:2]}.{normalized[2:5]}.{normalized[5:8]}/{normalized[8:12]}-{normalized[12:]}"
	return value


def looks_brazilian(value: str) -> bool:
	"""Whether a tax ID has the shape of a CPF or CNPJ, valid or not."""
	normalized = normalize(value)
	return bool(CPF_PATTERN.fullmatch(normalized) or CNPJ_PATTERN.fullmatch(normalized))


def validate_tax_id(doc, method=None):
	"""`validate` hook for Company, Customer and Supplier.

	A Brazilian record (country Brazil) must have a valid CPF or CNPJ, when it has a tax ID.
	A record without a country field is checked when its tax ID has the shape of a CPF or CNPJ.
	Valid values are stored formatted.
	"""
	if not doc.get("tax_id"):
		return

	country_field = COUNTRY_FIELDS.get(doc.doctype)
	is_brazilian = doc.get(country_field) == "Brazil" if country_field else looks_brazilian(doc.tax_id)
	if not is_brazilian:
		return

	if not (is_valid_cpf(doc.tax_id) or is_valid_cnpj(doc.tax_id)):
		frappe.throw(
			_("{0} is not a valid CPF or CNPJ").format(frappe.bold(doc.tax_id)), title=_("Invalid Tax ID")
		)

	doc.tax_id = format_tax_id(doc.tax_id)
