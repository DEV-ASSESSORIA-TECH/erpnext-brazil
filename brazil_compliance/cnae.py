"""Load the versioned IBGE table of CNAE subclasses into the site."""

import json
import re
from pathlib import Path

from brazil_compliance.catalog import sync_records

DOCTYPE = "BR CNAE"
SNAPSHOT_PATH = Path(__file__).parent / "data" / "cnae_subclasses.json"
CODE_PATTERN = re.compile(r"[0-9]{7}")


def is_valid_cnae_format(code) -> bool:
	return isinstance(code, str) and bool(CODE_PATTERN.fullmatch(code))


def format_cnae(code: str) -> str:
	"""`6201501` -> `6201-5/01`."""
	return f"{code[:4]}-{code[4]}/{code[5:]}"


def get_title(code: str, description: str) -> str:
	return f"{format_cnae(code)} - {description}"


def read_snapshot() -> dict:
	"""Read and validate the packaged CNAE snapshot."""
	snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
	for key in ("cnae_version", "snapshot_version", "reference_date", "source", "source_url", "subclasses"):
		if not snapshot.get(key):
			raise ValueError(f"CNAE snapshot is missing {key!r}")

	codes = set()
	for subclass in snapshot["subclasses"]:
		code = subclass.get("code")
		if not is_valid_cnae_format(code) or not subclass.get("description"):
			raise ValueError(f"Invalid subclass in CNAE snapshot: {subclass!r}")
		if code in codes:
			raise ValueError(f"Duplicate code in CNAE snapshot: {code}")
		codes.add(code)
	return snapshot


def sync_cnae() -> dict[str, int]:
	"""Converge BR CNAE to the packaged snapshot; safe to run repeatedly."""
	snapshot = read_snapshot()
	return sync_records(
		DOCTYPE,
		{
			subclass["code"]: {
				"cnae_code": subclass["code"],
				"description": subclass["description"],
				"title": get_title(subclass["code"], subclass["description"]),
				"cnae_version": snapshot["cnae_version"],
				"snapshot_version": snapshot["snapshot_version"],
				"reference_date": snapshot["reference_date"],
			}
			for subclass in snapshot["subclasses"]
		},
	)
