"""Company: tax regime consistent with the CRT and IBGE municipality code."""

import frappe
from frappe import _

from erpnext_brazil.simples_nacional import NOT_OPTED, SIMPLES_NACIONAL, situation_from_crt
from erpnext_brazil.validators.address import validate_ibge_municipality_code


def validate_tax_regime(doc) -> None:
	"""A Simples Nacional CRT sets the regime; CRT 3 requires Lucro Presumido or Lucro Real."""
	situation = situation_from_crt(doc.get("br_crt"))
	if not situation:
		return
	if situation.option != NOT_OPTED:
		doc.br_tax_regime = SIMPLES_NACIONAL
	elif doc.get("br_tax_regime") in (None, "", SIMPLES_NACIONAL):
		frappe.throw(
			_("With CRT {0}, the tax regime must be Lucro Presumido or Lucro Real").format(
				frappe.bold(doc.br_crt)
			),
			title=_("Invalid Tax Regime"),
		)


def validate_company(doc, method=None):
	"""`validate` hook for Company. Applies only to companies in Brazil."""
	if doc.get("country") != "Brazil":
		return
	validate_tax_regime(doc)
	validate_ibge_municipality_code(doc)
