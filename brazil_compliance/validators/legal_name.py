"""Warning for a record with a CNPJ and no legal name."""

import frappe
from frappe import _

from brazil_compliance.validators.tax_id import get_country, is_valid_cnpj


def warn_missing_legal_name(doc, method=None):
	"""`validate` hook for Company, Customer and Supplier. Never blocks saving.

	A Customer without an address has no known country and is warned too: its CNPJ is Brazilian.
	"""
	if (doc.get("br_legal_name") or "").strip() or not is_valid_cnpj(doc.get("tax_id")):
		return
	if get_country(doc) not in (None, "", "Brazil"):
		return
	frappe.msgprint(
		_(
			"Fill in the Legal Name: this record has a CNPJ, and {0} is used in its place while it is empty"
		).format(frappe.bold(doc.get(f"{doc.doctype.lower()}_name"))),
		title=_("Missing Legal Name"),
		indicator="orange",
		alert=True,
	)
