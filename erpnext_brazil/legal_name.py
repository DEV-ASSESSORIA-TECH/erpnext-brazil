"""Legal name (razão social) of a Company, Customer or Supplier, for print formats and integrations."""

import frappe

# Native name of each DocType: the everyday name, used when the legal name is empty.
NATIVE_NAME_FIELDS = {
	"Company": "company_name",
	"Customer": "customer_name",
	"Supplier": "supplier_name",
}


def get_legal_name(doctype: str, name: str) -> str | None:
	"""`br_legal_name`, or the native name when it is empty; None if the record does not exist.

	Also available in Jinja templates. The caller checks permissions.
	"""
	if doctype not in NATIVE_NAME_FIELDS:
		raise ValueError(f"{doctype} has no legal name")
	names = frappe.db.get_value(doctype, name, ["br_legal_name", NATIVE_NAME_FIELDS[doctype]])
	if not names:
		return None
	legal_name, native_name = names
	return (legal_name or "").strip() or native_name
