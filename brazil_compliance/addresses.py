"""Primary address of a Company, Customer or Supplier, for the address dialog."""

import frappe
from frappe import _
from frappe.contacts.doctype.address.address import get_address_display

PRIMARY_ADDRESS_FIELDS = {
	"Customer": "customer_primary_address",
	"Supplier": "supplier_primary_address",
}


@frappe.whitelist(methods=["POST"])
def set_primary_address(doctype: str, name: str, address: str) -> None:
	"""Make `address` the primary one of the record, as the menu of the native address list does.

	A Customer or Supplier is saved, so its tax ID and State Registration are validated with the address.
	Only then the address becomes the single one marked as primary, which is all that a Company has.
	"""
	if doctype != "Company" and doctype not in PRIMARY_ADDRESS_FIELDS:
		frappe.throw(_("Primary address is not available for {0}").format(_(doctype)))
	party = frappe.get_doc(doctype, name)
	party.check_permission("write")
	links = {"parenttype": "Address", "link_doctype": doctype, "link_name": name}
	linked = frappe.get_all("Dynamic Link", links, pluck="parent")
	if address not in linked:
		frappe.throw(_("Address {0} is not linked to {1}").format(frappe.bold(address), frappe.bold(name)))

	if field := PRIMARY_ADDRESS_FIELDS.get(doctype):
		party.set(field, address)
		party.primary_address = get_address_display(address)
		party.save()

	others = [other for other in linked if other != address]
	for other in frappe.get_all("Address", {"name": ["in", others], "is_primary_address": 1}, pluck="name"):
		doc = frappe.get_doc("Address", other)
		doc.check_permission("write")
		doc.db_set("is_primary_address", 0)
	doc = frappe.get_doc("Address", address)
	if not doc.is_primary_address:
		doc.check_permission("write")
		doc.db_set("is_primary_address", 1)
