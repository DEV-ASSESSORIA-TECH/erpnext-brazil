"""National service list of the NFS-e (LC 116/2003) and NBS: tables, Item fields and search."""

import json
import re
from pathlib import Path

import frappe
from frappe.query_builder import Case

from brazil_compliance.catalog import sync_records

SERVICE_DOCTYPE = "BR National Service"
NBS_DOCTYPE = "BR NBS"
DATA = Path(__file__).parent / "data"
SERVICE_PATTERN = re.compile(r"[0-9]{6}")
NBS_PATTERN = re.compile(r"[0-9]{9}")
SERVICE_ITEM_PATTERN = re.compile(r"[0-9]{2}\.[0-9]{2}")
# Where the ISS is due, by art. 3 of LC 116/2003.
ISS_LOCATIONS = ("Provider Establishment", "Place of Service", "Customer Establishment", "No ISS")


def format_service(code: str) -> str:
	"""`010101` -> `01.01.01`."""
	return f"{code[:2]}.{code[2:4]}.{code[4:]}"


def format_nbs(code: str) -> str:
	"""`115021000` -> `1.1502.10.00`."""
	return f"{code[0]}.{code[1:5]}.{code[5:7]}.{code[7:]}"


def read_snapshot(file: str, records: str, pattern: re.Pattern) -> dict:
	"""Read a packaged snapshot and check its metadata and codes."""
	snapshot = json.loads((DATA / file).read_text(encoding="utf-8"))
	for key in ("snapshot_version", "reference_date", "source", "source_url", records):
		if not snapshot.get(key):
			raise ValueError(f"{file} is missing {key!r}")
	codes = set()
	for record in snapshot[records]:
		if not pattern.fullmatch(record["code"]) or not record["description"]:
			raise ValueError(f"Invalid record in {file}: {record!r}")
		if record["code"] in codes:
			raise ValueError(f"Duplicate code in {file}: {record['code']}")
		codes.add(record["code"])
	return snapshot


def read_services() -> dict:
	snapshot = read_snapshot("national_services.json", "services", SERVICE_PATTERN)
	for service in snapshot["services"]:
		if (
			service["service_item"] != format_service(service["code"])[:5]
			or service["iss_location"] not in ISS_LOCATIONS
		):
			raise ValueError(f"Invalid record in national_services.json: {service!r}")
	return snapshot


def read_nbs() -> dict:
	snapshot = read_snapshot("nbs.json", "codes", NBS_PATTERN)
	for nbs in snapshot["codes"]:
		if not all(SERVICE_ITEM_PATTERN.fullmatch(item) for item in nbs["service_items"]):
			raise ValueError(f"Invalid record in nbs.json: {nbs!r}")
	return snapshot


def sync_services() -> dict[str, dict[str, int]]:
	"""Converge both tables to the packaged snapshots; safe to run repeatedly."""
	services, nbs = read_services(), read_nbs()
	return {
		SERVICE_DOCTYPE: sync_records(
			SERVICE_DOCTYPE,
			{
				service["code"]: {
					"service_code": service["code"],
					"title": f"{format_service(service['code'])} - {service['description']}",
					"description": service["description"],
					"service_item": service["service_item"],
					"service_item_description": service["service_item_description"],
					"iss_location": service["iss_location"],
					"snapshot_version": services["snapshot_version"],
					"reference_date": services["reference_date"],
				}
				for service in services["services"]
			},
		),
		NBS_DOCTYPE: sync_records(
			NBS_DOCTYPE,
			{
				code["code"]: {
					"nbs_code": code["code"],
					"title": f"{format_nbs(code['code'])} - {code['description']}",
					"description": code["description"],
					"service_items": ", ".join(code["service_items"]),
					"snapshot_version": nbs["snapshot_version"],
					"reference_date": nbs["reference_date"],
				}
				for code in nbs["codes"]
			},
		),
	}


def set_service_item(doc, method=None):
	"""`validate` hook for Item: the LC 116 item follows the national service code.

	A value typed before there was a national code is kept until one is chosen.
	"""
	if doc.get("br_national_service"):
		doc.br_service_code = frappe.db.get_value(SERVICE_DOCTYPE, doc.br_national_service, "service_item")
		return
	before = doc.get_doc_before_save()
	if before and before.get("br_national_service"):
		doc.br_service_code = None


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def search_nbs(doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict):
	"""Link query of `br_nbs`: every NBS code, those related to the LC 116 item `service_item` first."""
	nbs = frappe.qb.DocType(NBS_DOCTYPE)
	query = (
		frappe.qb.from_(nbs)
		.select(nbs.name, nbs.title)
		.where(nbs.name.like(f"%{txt}%") | nbs.title.like(f"%{txt}%"))
	)
	item = (filters or {}).get("service_item")
	if item and SERVICE_ITEM_PATTERN.fullmatch(str(item)):
		query = query.orderby(Case().when(nbs.service_items.like(f"%{item}%"), 0).else_(1))
	return query.orderby(nbs.name).limit(page_len).offset(start).run()
