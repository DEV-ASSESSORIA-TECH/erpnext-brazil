"""Address of a CEP."""

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit

from brazil_compliance.lookups import get_json, run_lookup
from brazil_compliance.validators.address import (
	fold,
	format_cep,
	normalize_ibge_municipality_code,
	normalize_state,
)


def fetch_opencep(cep: str) -> dict | None:
	data = get_json(f"https://opencep.com/v1/{cep}")
	if not data or data.get("error"):
		return None
	return get_address(data["logradouro"], data["bairro"], data["localidade"], data["uf"], data.get("ibge"))


def fetch_brasilapi(cep: str) -> dict | None:
	data = get_json(f"https://brasilapi.com.br/api/cep/v2/{cep}")
	if not data:
		return None
	ibge_code = (data.get("ibge") or {}).get("city")
	return get_address(data["street"], data["neighborhood"], data["city"], data["state"], ibge_code)


PROVIDERS = {"OpenCEP": fetch_opencep, "BrasilAPI": fetch_brasilapi}


def get_address(street, neighborhood, city, state, ibge_code) -> dict:
	"""Address fields that are not empty, with the municipality as in BR Municipality.

	A CEP that covers a whole municipality has no street or neighborhood.
	"""
	uf = normalize_state(state)
	if not uf or not city:
		raise ValueError("the provider returned no city or state")
	municipality = find_municipality(city, uf, ibge_code)
	values = {
		"address_line1": street,
		"br_neighborhood": neighborhood,
		"city": municipality.municipality_name if municipality else city,
		"state": uf,
		"br_ibge_municipality_code": municipality.name if municipality else None,
	}
	return {field: value.strip() for field, value in values.items() if value and value.strip()}


def find_municipality(city: str, uf: str, ibge_code=None):
	"""The BR Municipality with the code or, without one, with the name in the state."""
	fields = ["name", "municipality_name", "state"]
	code = normalize_ibge_municipality_code(str(ibge_code or ""))
	if code:
		municipality = frappe.db.get_value("BR Municipality", code, fields, as_dict=True)
		if municipality and municipality.state == uf:
			return municipality
	for municipality in frappe.get_all("BR Municipality", filters={"state": uf}, fields=fields, limit=0):
		if fold(municipality.municipality_name) == fold(city):
			return municipality
	return None


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=30, seconds=60, ip_based=False, user_based=True)
def lookup_cep(cep: str) -> dict:
	"""Address of `cep`, its source and date. Requires permission to create or change addresses."""
	if not (frappe.has_permission("Address", "write") or frappe.has_permission("Address", "create")):
		raise frappe.PermissionError
	formatted = format_cep(cep)
	if not formatted:
		frappe.throw(
			_("{0} is not a valid CEP: it must have 8 digits").format(frappe.bold(cep)),
			title=_("Invalid CEP"),
		)
	return run_lookup("cep", formatted.replace("-", ""), PROVIDERS)
