"""State registration and taxpayer indicator validation for Brazilian records."""

import frappe
from erpbrasil.base.fiscal import ie
from frappe import _
from frappe.contacts.doctype.address.address import get_default_address

from erpnext_brazil.validators.address import normalize_state
from erpnext_brazil.validators.customer import get_customer_address
from erpnext_brazil.validators.tax_id import get_country

TAXPAYER_INDICATORS = {"1", "2", "9"}


def get_state_registration_state(doc) -> str | None:
	"""Read the UF from the default linked address or the address fields in quick entry."""
	if doc.doctype == "Customer":
		address = get_customer_address(doc)
		return address.state if address else None

	address_name = doc.get("supplier_primary_address")
	if doc.doctype == "Company" or (not address_name and doc.name):
		address_name = get_default_address(doc.doctype, doc.name)

	if address_name:
		return frappe.db.get_value("Address", address_name, "state")

	if doc.doctype != "Company" and doc.get("address_line1"):
		return doc.get("state")

	return None


def validate_state_registration(doc, method=None) -> None:
	"""`validate` hook for Company, Customer and Supplier."""
	if get_country(doc) != "Brazil":
		return

	indicator = doc.get("br_taxpayer_indicator")
	if indicator and indicator not in TAXPAYER_INDICATORS:
		frappe.throw(
			_("Taxpayer indicator {0} is invalid; choose 1, 2, or 9").format(frappe.bold(indicator)),
			title=_("Invalid Taxpayer Indicator"),
		)

	registration = doc.get("br_state_registration")
	if not registration or not registration.strip():
		return
	registration = registration.strip()

	uf = normalize_state(get_state_registration_state(doc))
	if not uf:
		frappe.throw(
			_("A valid Brazilian state (UF) is required to validate the State Registration"),
			title=_("Invalid State Registration"),
		)

	if not ie.validar(uf.lower(), registration):
		frappe.throw(
			_("{0} is not a valid State Registration for {1}").format(
				frappe.bold(registration), frappe.bold(uf)
			),
			title=_("Invalid State Registration"),
		)

	formatted_registration = ie.formata(uf.lower(), registration)
	if ie.validar(uf.lower(), formatted_registration):
		doc.br_state_registration = formatted_registration
