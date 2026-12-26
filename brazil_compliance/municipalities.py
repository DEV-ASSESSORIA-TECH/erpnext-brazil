"""Load the versioned IBGE municipality snapshot into the site."""

import json
from pathlib import Path

import frappe
from frappe.query_builder import Case

from brazil_compliance.catalog import sync_records
from brazil_compliance.validators.address import UF_BY_IBGE_CODE, normalize_ibge_municipality_code

DOCTYPE = "BR Municipality"
SNAPSHOT_PATH = Path(__file__).parent / "data" / "ibge_municipalities.json"


def get_title(name: str, state: str) -> str:
	"""`Santos/SP`: many municipalities of different states have the same name."""
	return f"{name}/{state}"


def read_snapshot() -> dict:
	"""Read and validate the packaged municipality snapshot."""
	snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
	for key in ("snapshot_version", "reference_date", "source", "source_url", "municipalities"):
		if key not in snapshot:
			raise ValueError(f"IBGE municipality snapshot is missing {key!r}")
	if not snapshot["municipalities"]:
		raise ValueError("IBGE municipality snapshot is empty")

	codes = set()
	for municipality in snapshot["municipalities"]:
		code = municipality.get("code")
		state = municipality.get("state")
		if (
			not isinstance(code, str)
			or normalize_ibge_municipality_code(code) != code
			or not state
			or UF_BY_IBGE_CODE[code[:2]] != state
			or not municipality.get("name")
		):
			raise ValueError(f"Invalid municipality in IBGE snapshot: {municipality!r}")
		if code in codes:
			raise ValueError(f"Duplicate municipality code in IBGE snapshot: {code}")
		codes.add(code)
	return snapshot


def sync_municipalities() -> dict[str, int]:
	"""Converge BR Municipality to the packaged snapshot; safe to run repeatedly."""
	snapshot = read_snapshot()
	expected = {
		municipality["code"]: {
			"municipality_code": municipality["code"],
			"municipality_name": municipality["name"],
			"state": municipality["state"],
			"title": get_title(municipality["name"], municipality["state"]),
			"snapshot_version": snapshot["snapshot_version"],
			"reference_date": snapshot["reference_date"],
		}
		for municipality in snapshot["municipalities"]
	}
	return sync_records(DOCTYPE, expected)


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def search_municipalities(
	doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict | list | None = None
):
	"""Link query of BR Municipality: the exact name first, then those that start with it."""
	municipality = frappe.qb.DocType(DOCTYPE)
	name = municipality.municipality_name
	return (
		frappe.qb.get_query(
			DOCTYPE, fields=["name", "title"], filters=filters or None, ignore_permissions=False
		)
		.where(municipality.name.like(f"%{txt}%") | municipality.title.like(f"%{txt}%"))
		.orderby(Case().when(name == txt, 0).when(name.like(f"{txt}%"), 1).else_(2))
		.orderby(name)
		.orderby(municipality.state)
		.limit(page_len)
		.offset(start)
		.run()
	)
