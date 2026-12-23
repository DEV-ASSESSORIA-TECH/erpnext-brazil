"""ISS rates by municipality and service: lookup and import of the official NFS-e files."""

import csv
import re
from datetime import date

import frappe
from frappe import _
from frappe.utils import cstr, getdate, now

from erpnext_brazil.services import SERVICE_DOCTYPE
from erpnext_brazil.validators.address import UF_BY_IBGE_CODE

DOCTYPE = "BR ISS Rate"
MANUAL = "Manual"
IMPORTED = "Imported"

# Art. 8, II and art. 8-A of LC 116/2003.
MAX_RATE = 5
MIN_RATE = 2
ITEMS_WITHOUT_MIN_RATE = ("07.02", "07.05", "16.01")

HEADER = [
	"codigo_ibge",
	"uf",
	"nome_municipio",
	"codigo_servico",
	"incidencia",
	"aliquota",
	"dt_ini",
	"dt_fim",
]
# National code and the municipality's own suffix, `000` when there is none: `01.01.01.000`.
FILE_SERVICE = re.compile(r"(\d{2})\.(\d{2})\.(\d{2})\.000")
FILE_DATE = re.compile(r"(\d{4}-\d{2}-\d{2})(T\d{2}:\d{2}:\d{2})?")
FILE_RATE = re.compile(r"\d{1,3}([.,]\d+)?")
# Rejected rows kept to be shown; all of them are counted.
MAX_REJECTIONS_SHOWN = 1000


def get_iss_rate(municipality: str, national_service: str, on_date) -> float | None:
	"""ISS rate in force on `on_date`, None when there is none. Does not check permissions.

	A manual rate prevails over an imported one. Among overlapping periods, the last to start prevails.
	"""
	rate = frappe.qb.DocType(DOCTYPE)
	on_date = getdate(on_date)
	found = (
		frappe.qb.from_(rate)
		.select(rate.rate)
		.where(rate.municipality == municipality)
		.where(rate.national_service == national_service)
		.where(rate.from_date <= on_date)
		.where(rate.to_date.isnull() | (rate.to_date >= on_date))
		.orderby(rate.source == MANUAL, order=frappe.qb.desc)
		.orderby(rate.from_date, order=frappe.qb.desc)
		.limit(1)
	).run()
	return found[0][0] if found else None


def is_valid_rate(national_service: str, rate: float) -> bool:
	"""Between 2% and 5%; three items of LC 116 have no minimum. `national_service` is `010101`."""
	item = f"{national_service[:2]}.{national_service[2:4]}"
	return (0 if item in ITEMS_WITHOUT_MIN_RATE else MIN_RATE) <= rate <= MAX_RATE


def read_rows(content: str | bytes) -> list[list[str]]:
	"""Data rows of a state CSV; throws when it is not one."""
	try:
		text = content.decode("utf-8") if isinstance(content, bytes) else content
	except UnicodeDecodeError:
		text = ""
	lines = text.removeprefix("\ufeff").splitlines()
	if not lines or lines[0].split(";") != HEADER:
		frappe.throw(
			_(
				"This is not a rates file of the NFS-e portal. Extract the ZIP file and upload the CSV of a state."
			),
			title=_("Invalid File"),
		)
	return [row for row in csv.reader(lines[1:], delimiter=";", quoting=csv.QUOTE_NONE) if row]


def get_state(rows: list[list[str]]) -> str:
	"""UF of the file; throws when it does not have exactly one."""
	states = {UF_BY_IBGE_CODE.get(row[0][:2]) for row in rows}
	if len(states) != 1 or None in states:
		frappe.throw(
			_("The file must have the rates of a single state. Upload the CSV of a state, not the TXT file."),
			title=_("Invalid File"),
		)
	return states.pop()


def suggest_municipalities(state: str) -> list[dict]:
	"""Code and name of the municipalities, in `state`, of the companies and of the addresses of
	companies and customers."""
	codes = set(frappe.get_all("Company", {"country": "Brazil"}, pluck="br_ibge_municipality_code"))
	address, link = frappe.qb.DocType("Address"), frappe.qb.DocType("Dynamic Link")
	codes.update(
		code
		for (code,) in frappe.qb.from_(address)
		.join(link)
		.on((link.parent == address.name) & (link.parenttype == "Address"))
		.select(address.br_ibge_municipality_code)
		.distinct()
		.where(
			link.link_doctype.isin(("Company", "Customer"))
			& (address.country == "Brazil")
			& (address.disabled == 0)
		)
		.run()
	)
	return frappe.get_all(
		"BR Municipality",
		{"name": ["in", [code for code in codes if code]], "state": state},
		["name", "municipality_name"],
		order_by="municipality_name",
	)


def parse_row(row: list[str], services: set[str]) -> tuple[str, float, date, date | None]:
	"""(service, rate, start, end) of a row. Raises ValueError with the reason when it is invalid."""
	if len(row) != len(HEADER):
		raise ValueError(_("Wrong number of columns"))
	service_match = FILE_SERVICE.fullmatch(row[3])
	service = "".join(service_match.groups()) if service_match else ""
	if service not in services:
		raise ValueError(_("Service code is not in the national list"))
	if not row[5]:
		raise ValueError(_("No rate"))
	if not FILE_RATE.fullmatch(row[5]):
		raise ValueError(_("Invalid rate"))
	rate = float(row[5].replace(",", "."))
	if not is_valid_rate(service, rate):
		raise ValueError(_("Rate outside the limits of LC 116"))
	start, end = parse_date(row[6]), parse_date(row[7]) if row[7] else None
	if end and end < start:
		raise ValueError(_("The period ends before it starts"))
	return service, rate, start, end


def parse_date(value: str) -> date:
	match = FILE_DATE.fullmatch(value)
	try:
		return date.fromisoformat(match[1] if match else "")
	except ValueError:
		raise ValueError(_("Invalid date")) from None


def import_rates(rows: list[list[str]], municipalities: list[str] | None) -> dict:
	"""Replace the imported rates of `municipalities` (None: all in the file) with those of `rows`.

	Municipalities without any accepted row keep the rates they have. Returns the counts, the
	municipalities not found, those with every row rejected and the rejected rows with their reasons.
	"""
	in_file = {row[0] for row in rows}
	state = get_state(rows)
	known = set(frappe.get_all("BR Municipality", {"state": state}, pluck="name"))
	chosen = known if municipalities is None else known.intersection(municipalities)
	services = set(frappe.get_all(SERVICE_DOCTYPE, pluck="name"))

	values, reasons, rejections, seen = [], {}, [], set()
	timestamp, user = now(), frappe.session.user
	for line, row in enumerate(rows, start=2):
		municipality = row[0]
		if municipality not in chosen and (municipalities is not None or municipality in known):
			continue
		try:
			if municipality not in known:
				raise ValueError(_("Municipality is not in the IBGE table"))
			service, rate, start, end = parse_row(row, services)
			if (municipality, service, start) in seen:
				raise ValueError(_("Repeated start date for the same service"))
		except ValueError as error:
			reason = cstr(error)
			reasons[reason] = reasons.get(reason, 0) + 1
			if len(rejections) < MAX_REJECTIONS_SHOWN:
				name, code = (row[2], row[3]) if len(row) > 3 else (municipality, "")
				rejections.append({"line": line, "municipality": name, "service": code, "reason": reason})
			continue
		seen.add((municipality, service, start))
		values.append(
			(
				frappe.generate_hash(length=16),
				timestamp,
				timestamp,
				user,
				user,
				municipality,
				service,
				rate,
				start,
				end,
				IMPORTED,
			)
		)

	replaced = sorted({municipality for municipality, _service, _start in seen})
	if replaced:
		# Two imports of the same municipality run one after the other.
		municipality_table = frappe.qb.DocType("BR Municipality")
		frappe.qb.from_(municipality_table).select(municipality_table.name).where(
			municipality_table.name.isin(replaced)
		).orderby(municipality_table.name).for_update().run()
		frappe.db.delete(DOCTYPE, {"municipality": ["in", replaced], "source": IMPORTED})
	if values:
		frappe.db.bulk_insert(
			DOCTYPE,
			[
				"name",
				"creation",
				"modified",
				"owner",
				"modified_by",
				"municipality",
				"national_service",
				"rate",
				"from_date",
				"to_date",
				"source",
			],
			values,
			chunk_size=5000,
		)
	return {
		"imported": len(values),
		"rejected": sum(reasons.values()),
		"reasons": reasons,
		"rejections": rejections,
		"missing": get_names(chosen - in_file),
		"all_rejected": get_names((chosen & in_file).difference(replaced)),
	}


def get_names(municipalities: set[str]) -> list[str]:
	if not municipalities:
		return []
	return frappe.get_all(
		"BR Municipality",
		{"name": ["in", list(municipalities)]},
		pluck="municipality_name",
		order_by="municipality_name",
	)
