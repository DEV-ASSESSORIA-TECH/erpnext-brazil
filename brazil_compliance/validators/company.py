"""Company: tax regime consistent with the CRT and IBGE municipality code."""

import frappe
from frappe import _

from brazil_compliance.simples_nacional import NOT_OPTED, SIMPLES_NACIONAL, situation_from_crt
from brazil_compliance.validators.address import validate_ibge_municipality_code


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


def validate_iss_accounts(doc) -> None:
	for field in ("br_iss_expense_account", "br_iss_payable_account"):
		account = doc.get(field)
		if account and frappe.db.get_value("Account", account, ["company", "is_group"]) != (doc.name, 0):
			frappe.throw(
				_("{0} must be an account of {1} that is not a group").format(
					frappe.bold(_(doc.meta.get_label(field))), frappe.bold(doc.name)
				),
				title=_("Invalid Account"),
			)


def validate_company(doc, method=None):
	"""`validate` hook for Company. Applies only to companies in Brazil."""
	if doc.get("country") != "Brazil":
		return
	validate_tax_regime(doc)
	validate_ibge_municipality_code(doc)
	validate_iss_accounts(doc)
