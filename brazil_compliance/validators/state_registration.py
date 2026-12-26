"""State registration and taxpayer indicator validation for Brazilian records."""

import frappe
from erpbrasil.base.fiscal import ie
from frappe import _
from frappe.contacts.doctype.address.address import get_default_address

from brazil_compliance.validators.address import (
	UF_BY_IBGE_CODE,
	normalize_ibge_municipality_code,
	normalize_state,
)
from brazil_compliance.validators.customer import ADDRESS_IS_NEXT, get_customer_address
from brazil_compliance.validators.tax_id import get_country

# Stored name: code in fiscal documents (indIEDest).
TAXPAYER_INDICATORS = {"Contribuinte": "1", "Contribuinte isento": "2", "Não contribuinte": "9"}
TAXPAYER_INDICATOR_NAMES = {code: name for name, code in TAXPAYER_INDICATORS.items()}


def get_taxpayer_indicator_code(indicator: str | None) -> str | None:
	"""The fiscal document code of a stored indicator: `Não contribuinte` -> `9`."""
	return TAXPAYER_INDICATORS.get(indicator or "")


def get_state_registration_state(doc) -> str | None:
	"""Read the UF from the default linked address or the address fields in quick entry.

	A Company without an address uses its IBGE municipality code.
	"""
	if doc.doctype == "Customer":
		address = get_customer_address(doc)
		return address.state if address else None

	address_name = doc.get("supplier_primary_address")
	if doc.doctype == "Company" or (not address_name and doc.name):
		address_name = get_default_address(doc.doctype, doc.name)

	if address_name:
		return frappe.db.get_value("Address", address_name, "state")

	if doc.doctype == "Company":
		# A new Company has no address yet.
		code = normalize_ibge_municipality_code(doc.get("br_ibge_municipality_code"))
		return UF_BY_IBGE_CODE[code[:2]] if code else None

	if doc.get("address_line1"):
		return doc.get("state")

	return None


def validate_state_registration(doc, method=None) -> None:
	"""`validate` hook for Company, Customer and Supplier."""
	# The API may send the fiscal code.
	indicator = doc.get("br_taxpayer_indicator")
	if indicator in TAXPAYER_INDICATOR_NAMES:
		indicator = doc.br_taxpayer_indicator = TAXPAYER_INDICATOR_NAMES[indicator]

	if get_country(doc) != "Brazil":
		return

	if indicator and indicator not in TAXPAYER_INDICATORS:
		frappe.throw(
			_("Taxpayer indicator {0} is invalid; choose one of: {1}").format(
				frappe.bold(indicator), ", ".join(TAXPAYER_INDICATORS)
			),
			title=_("Invalid Taxpayer Indicator"),
		)

	registration = doc.get("br_state_registration")
	if not registration or not registration.strip():
		return
	registration = registration.strip()

	state = get_state_registration_state(doc)
	if not state and doc.doctype != "Company":
		# Its address is created after it, and saving it as the primary one validates the registration.
		if doc.get(ADDRESS_IS_NEXT):
			return
		frappe.msgprint(
			_("Add an address with the state to validate the State Registration"),
			title=_("State Registration Not Validated"),
			indicator="orange",
			alert=True,
		)
		return
	uf = normalize_state(state)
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
