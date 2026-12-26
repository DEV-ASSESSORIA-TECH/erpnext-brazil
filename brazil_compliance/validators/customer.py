"""Customer: the address that decides whether it is Brazilian, and a warning when there is none."""

import frappe
from frappe import _

# Sent by the forms and dialogs that open the address right after saving: they warn if it is not created.
ADDRESS_IS_NEXT = "__br_address_is_next"


def get_customer_address(doc):
	"""Country and state of the address that decides the Customer's validations; None without an address.

	In order: the primary address of the Customer, the address typed in quick entry, and the enabled linked
	addresses. ERPNext creates the quick entry address only after saving, from the values sent with the form.
	Among the linked addresses, the one marked as primary wins, then one in Brazil, then the oldest.
	Without any of them, the country chosen in quick entry, which is not stored.
	"""
	if doc.get("customer_primary_address"):
		return frappe.db.get_value(
			"Address", doc.customer_primary_address, ["country", "state"], as_dict=True
		)
	if doc.get("address_line1"):
		return frappe._dict(country=doc.get("country"), state=doc.get("state"))
	typed = frappe._dict(country=doc.country, state=None) if doc.get("country") else None
	if not doc.get("name"):
		return typed
	addresses = frappe.get_all(
		"Address",
		filters=[
			["Dynamic Link", "link_doctype", "=", "Customer"],
			["Dynamic Link", "link_name", "=", doc.name],
			["disabled", "=", 0],
		],
		fields=["country", "state", "is_primary_address"],
		order_by="is_primary_address desc, creation asc",
	)
	if not addresses:
		return typed
	if addresses[0].is_primary_address:
		return addresses[0]
	return next((address for address in addresses if address.country == "Brazil"), addresses[0])


def warn_missing_address(doc, method=None):
	"""`validate` hook for Customer. Without an address the country is unknown and nothing is validated."""
	if not (doc.get("tax_id") or doc.get("br_state_registration")) or get_customer_address(doc):
		return
	if doc.get(ADDRESS_IS_NEXT):
		return
	frappe.msgprint(
		_("Add an address to validate the Tax ID and the State Registration of this Customer"),
		title=_("Customer Not Validated"),
		indicator="orange",
		alert=True,
	)
