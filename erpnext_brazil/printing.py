"""Default print format of the Sales Invoice and what its template needs."""

import frappe
from num2words import num2words

DOCTYPE = "Sales Invoice"
PRINT_FORMAT = "BR Sales Invoice"
# What ERPNext chooses on install; any other default is a choice of the site.
NATIVE_PRINT_FORMAT = "Sales Invoice Classic"


def get_amount_in_words(amount: float, currency: str) -> str | None:
	"""An amount in reais in words, when printing in Portuguese; None in the other cases.

	Also available in Jinja templates.
	"""
	if currency != "BRL" or not (frappe.local.lang or "").lower().startswith("pt"):
		return None
	words = num2words(round(float(amount), 2), lang="pt_BR", to="currency")
	return words[0].upper() + words[1:]


def set_default_print_format() -> None:
	"""Replace ERPNext's default print format of the Sales Invoice. Runs once per site: `after_install`
	hook and patch, so a later choice of the site is kept."""
	if frappe.get_meta(DOCTYPE).default_print_format not in (None, "", NATIVE_PRINT_FORMAT):
		return
	frappe.make_property_setter(
		{
			"doctype": DOCTYPE,
			"doctype_or_field": "DocType",
			"property": "default_print_format",
			"value": PRINT_FORMAT,
			"property_type": "Link",
		},
		validate_fields_for_doctype=False,
	)
	frappe.clear_cache(doctype=DOCTYPE)
