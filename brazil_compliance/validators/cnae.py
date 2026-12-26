"""Main and secondary CNAEs of a Company, Customer or Supplier."""

import frappe
from frappe import _


def validate_cnaes(doc, method=None):
	"""`validate` hook for Company, Customer and Supplier.

	Each CNAE appears once. Frappe's link validation rejects codes missing from BR CNAE.
	"""
	seen = {doc.get("br_main_cnae")} - {None, ""}
	for row in doc.get("br_secondary_cnaes") or []:
		if not row.cnae:
			continue
		if row.cnae in seen:
			title = frappe.db.get_value("BR CNAE", row.cnae, "title") or row.cnae
			frappe.throw(
				_("CNAE {0} is repeated: inform it once, as main or secondary").format(frappe.bold(title)),
				title=_("Repeated CNAE"),
			)
		seen.add(row.cnae)
