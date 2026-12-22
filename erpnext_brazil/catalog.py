"""Converge a reference DocType to the records of a packaged snapshot."""

import frappe


def sync_records(doctype: str, expected: dict[str, dict]) -> dict[str, int]:
	"""Insert, update and delete records until `doctype` has only `expected`; safe to run repeatedly.

	`expected` maps each record name to its field values. Returns the number of records by action.
	"""
	fields = list(next(iter(expected.values())))
	existing = {row.name: row for row in frappe.get_all(doctype, fields=["name", *fields], limit=0)}
	result = {"inserted": 0, "updated": 0, "deleted": 0, "unchanged": 0}

	for name, values in expected.items():
		current = existing.get(name)
		if not current:
			frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)
			result["inserted"] += 1
		elif any(str(current.get(field)) != str(value) for field, value in values.items()):
			frappe.db.set_value(doctype, name, values, update_modified=False)
			result["updated"] += 1
		else:
			result["unchanged"] += 1

	for name in existing.keys() - expected.keys():
		frappe.db.delete(doctype, {"name": name})
		result["deleted"] += 1
	return result
