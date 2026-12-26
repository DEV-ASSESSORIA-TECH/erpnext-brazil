"""Brazilian values for records that Frappe and ERPNext create before this app is installed.

Runs once per site, as `after_install` hook and, except for the tax templates, patch: only native values are replaced, and a later
choice of the site is kept.
"""

import json

import frappe
from frappe.contacts.doctype.address_template.address_template import get_default_address_template

from brazil_compliance.company_setup import ERPNEXT_TEMPLATES, PURCHASE_TEMPLATE, SALES_TEMPLATE

CURRENCY = "BRL"
SMALLEST_FRACTION = 0.01


def unset_default_tax_templates() -> None:
	"""`after_install` hook: ERPNext's Brazilian templates are no longer the default of companies that still
	have no ledger entries. They add to the price taxes that are already in it, and those of the default
	company are also copied to the invoices of the others, which cannot be saved with them."""
	for company in frappe.get_all("Company", {"country": "Brazil"}, pluck="name"):
		if frappe.db.exists("GL Entry", {"company": company}):
			continue
		for doctype in (SALES_TEMPLATE, PURCHASE_TEMPLATE):
			filters = {"company": company, "title": ["like", f"{ERPNEXT_TEMPLATES}%"], "is_default": 1}
			for name in frappe.get_all(doctype, filters, pluck="name"):
				frappe.db.set_value(doctype, name, "is_default", 0)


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
	with open(frappe.get_app_path("brazil_compliance", "manifests", "address_template.json")) as file:
		spec = json.load(file)["resources"][0]["spec"]
	name = spec["identity"]["name"]
	if not frappe.db.exists("Address Template", name):
		return
	template = frappe.get_doc("Address Template", name)
	if (template.template or "").strip() == get_default_address_template().strip():
		template.template = spec["fields"]["template"]
		template.save(ignore_permissions=True)
