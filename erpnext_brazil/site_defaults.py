"""Brazilian values for records that Frappe and ERPNext create before this app is installed.

Runs once per site, as `after_install` hook and patch: only native values are replaced, and a later
choice of the site is kept.
"""

import json

import frappe
from frappe.contacts.doctype.address_template.address_template import get_default_address_template

CURRENCY = "BRL"
SMALLEST_FRACTION = 0.01


def set_site_defaults() -> None:
	set_smallest_currency_fraction()
	replace_native_address_template()


def set_smallest_currency_fraction() -> None:
	"""Round totals in reais to the cent. Without the fraction, ERPNext rounds them to whole reais."""
	if not frappe.db.exists("Currency", CURRENCY):
		return
	currency = frappe.get_doc("Currency", CURRENCY)
	if not currency.smallest_currency_fraction_value:
		currency.smallest_currency_fraction_value = SMALLEST_FRACTION
		currency.save(ignore_permissions=True)


def replace_native_address_template() -> None:
	"""Use this app's template when Brazil still has the generic one, which the setup wizard creates
	and the manifest, with the `default` policy, keeps."""
	with open(frappe.get_app_path("erpnext_brazil", "manifests", "address_template.json")) as file:
		spec = json.load(file)["resources"][0]["spec"]
	name = spec["identity"]["name"]
	if not frappe.db.exists("Address Template", name):
		return
	template = frappe.get_doc("Address Template", name)
	if (template.template or "").strip() == get_default_address_template().strip():
		template.template = spec["fields"]["template"]
		template.save(ignore_permissions=True)
