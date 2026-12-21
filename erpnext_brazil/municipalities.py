"""Load the versioned IBGE municipality snapshot into the site."""

import json
from pathlib import Path

import frappe

from erpnext_brazil.validators.address import UF_BY_IBGE_CODE, normalize_ibge_municipality_code

DOCTYPE = "BR Municipality"
SNAPSHOT_PATH = Path(__file__).parent / "data" / "ibge_municipalities.json"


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
			"snapshot_version": snapshot["snapshot_version"],
			"reference_date": snapshot["reference_date"],
		}
		for municipality in snapshot["municipalities"]
	}
	existing = {
		row.municipality_code: row
		for row in frappe.get_all(
			DOCTYPE,
			fields=[
				"name",
				"municipality_code",
				"municipality_name",
				"state",
				"snapshot_version",
				"reference_date",
			],
			limit_page_length=0,
		)
	}
	result = {"inserted": 0, "updated": 0, "deleted": 0, "unchanged": 0}

	for code, values in expected.items():
		current = existing.get(code)
		if not current:
			frappe.get_doc({"doctype": DOCTYPE, **values}).insert(ignore_permissions=True)
			result["inserted"] += 1
		elif any(str(current.get(field)) != str(value) for field, value in values.items()):
			frappe.db.set_value(DOCTYPE, current.name, values, update_modified=False)
			result["updated"] += 1
		else:
			result["unchanged"] += 1

	for code in existing.keys() - expected.keys():
		frappe.db.delete(DOCTYPE, {"name": existing[code].name})
		result["deleted"] += 1
	return result
