"""Simples Nacional tables (Anexos I to V) and the effective rates they give.

The rates are calculated from the packaged snapshot; `BR Simples Nacional Table` shows it in the desk.
"""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import frappe
from frappe.utils import cstr, getdate

DOCTYPE = "BR Simples Nacional Table"
SNAPSHOT_PATH = Path(__file__).parent / "data" / "simples_nacional_tables.json"

ANNEXES = ("I", "II", "III", "IV", "V")
BRACKETS = 6
# Paid out of the Simples Nacional above the sublimit, which is the end of the 5th bracket.
SUBLIMIT_TAXES = ("ICMS", "ISS", "IBS")
TAXES = ("IRPJ", "CSLL", "COFINS", "PIS", "CBS", "CPP", "IPI", "ICMS", "ISS", "IBS")


@dataclass(frozen=True)
class EffectiveRate:
	"""Rates in percent, without rounding."""

	annex: str
	bracket: int
	nominal_rate: float
	taxes: dict[str, float]
	"""Effective rate of each tax."""

	@property
	def rate(self) -> float:
		"""(RBT12 x nominal rate - deduction) / RBT12, plus the taxes that follow the 5th bracket."""
		return sum(self.taxes.values())

	@property
	def iss(self) -> float:
		return self.taxes.get("ISS", 0)


@cache
def read_snapshot() -> dict:
	"""Read and validate the packaged tables. Cached: the callers do not change it."""
	snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
	if not snapshot.get("snapshot_version") or not snapshot.get("tables"):
		raise ValueError("Simples Nacional snapshot is incomplete")
	for table in snapshot["tables"]:
		brackets = table["brackets"]
		limits = [bracket["up_to"] for bracket in brackets]
		valid = (
			table["annex"] in ANNEXES
			and len(brackets) == BRACKETS
			and limits == sorted(set(limits))
			and all(set(bracket["shares"]) <= set(TAXES) for bracket in brackets)
			and all(abs(sum(bracket["shares"].values()) - 100) < 0.001 for bracket in brackets)
		)
		if not valid:
			raise ValueError(f"Invalid Simples Nacional table: {table['annex']} {table['valid_from']}")
	return snapshot


def get_table(annex: str, on_date) -> dict | None:
	"""Table of `annex`, such as `III`, in force on `on_date`; None out of the years of the snapshot."""
	day = str(getdate(on_date))
	for table in read_snapshot()["tables"]:
		if table["annex"] == annex and table["valid_from"] <= day <= (table["valid_to"] or day):
			return table
	return None


def get_effective_rate(annex: str, rbt12: float, on_date) -> EffectiveRate | None:
	"""Effective rate for the gross revenue of 12 months; None without a table on `on_date`.

	CGSN Resolution 140/2018, art. 21. Above the sublimit, ICMS, ISS and IBS follow the 5th bracket.
	"""
	table = get_table(annex, on_date)
	if not table:
		return None
	rbt12 = max(rbt12, 1)
	brackets = table["brackets"]
	number = next((i for i, bracket in enumerate(brackets) if rbt12 <= bracket["up_to"]), BRACKETS - 1)
	bracket = brackets[number]
	rate = calculate_rate(bracket, rbt12)
	taxes = {tax: rate * share / 100 for tax, share in bracket["shares"].items()}
	if number == BRACKETS - 1:
		fifth = brackets[number - 1]
		fifth_rate = calculate_rate(fifth, rbt12)
		taxes |= {
			tax: fifth_rate * share / 100 for tax, share in fifth["shares"].items() if tax in SUBLIMIT_TAXES
		}
		if "ISS" in taxes:
			taxes["ISS"] = min(taxes["ISS"], table["max_iss_rate"])
	else:
		limit_iss(taxes, table["max_iss_rate"])
	return EffectiveRate(annex, number + 1, bracket["rate"], taxes)


def calculate_rate(bracket: dict, rbt12: float) -> float:
	return (rbt12 * bracket["rate"] / 100 - bracket["deduction"]) / rbt12 * 100


def limit_iss(taxes: dict[str, float], maximum: float) -> None:
	"""What passes the maximum of the ISS goes to the other taxes, in proportion."""
	excess = taxes.get("ISS", 0) - maximum
	if excess <= 0:
		return
	others = sum(rate for tax, rate in taxes.items() if tax != "ISS")
	for tax in taxes:
		taxes[tax] = maximum if tax == "ISS" else taxes[tax] * (1 + excess / others)


def get_name(table: dict) -> str:
	return f"Anexo {table['annex']} - {table['valid_from'][:4]}"


def sync_simples_tables() -> dict[str, int]:
	"""Converge the DocType to the packaged tables; safe to run repeatedly."""
	snapshot = read_snapshot()
	result = {"inserted": 0, "updated": 0, "deleted": 0, "unchanged": 0}
	expected = {get_name(table): table for table in snapshot["tables"]}
	existing = set(frappe.get_all(DOCTYPE, pluck="name", limit=0))
	for name in existing - expected.keys():
		frappe.delete_doc(DOCTYPE, name, ignore_permissions=True, force=True)
		result["deleted"] += 1
	for name, table in expected.items():
		doc = frappe.get_doc(DOCTYPE, name) if name in existing else frappe.new_doc(DOCTYPE)
		before = get_content(doc)
		doc.update(
			{
				"title": name,
				"annex": f"Anexo {table['annex']}",
				"valid_from": table["valid_from"],
				"valid_to": table["valid_to"],
				"max_iss_rate": table["max_iss_rate"],
				"source": table["source"],
				"source_url": table["source_url"],
				"snapshot_version": snapshot["snapshot_version"],
			}
		)
		doc.set(
			"brackets",
			[
				{
					"up_to": bracket["up_to"],
					"nominal_rate": bracket["rate"],
					"deduction": bracket["deduction"],
					**{tax.lower(): bracket["shares"].get(tax, 0) for tax in TAXES},
				}
				for bracket in table["brackets"]
			],
		)
		if name in existing and get_content(doc) == before:
			result["unchanged"] += 1
			continue
		doc.save(ignore_permissions=True)
		result["updated" if name in existing else "inserted"] += 1
	return result


def get_content(doc) -> list:
	fields = ("title", "annex", "valid_from", "valid_to", "source", "source_url", "snapshot_version")
	numbers = ("up_to", "nominal_rate", "deduction", *(tax.lower() for tax in TAXES))
	return [
		*(cstr(doc.get(field)) for field in fields),
		float(doc.max_iss_rate or 0),
		*([float(row.get(field) or 0) for field in numbers] for row in doc.brackets),
	]
