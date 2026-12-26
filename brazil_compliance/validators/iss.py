"""ISS of sales invoices: where it is due, its rate and amount. Taxes come from the native templates."""

import frappe
from frappe import _
from frappe.utils import flt, fmt_money, nowdate

from brazil_compliance.iss_rates import MAX_RATE, get_iss_rate
from brazil_compliance.services import format_service
from brazil_compliance.simples_months import get_withholding_rate
from brazil_compliance.simples_nacional import ME_EPP, MEI, situation_from_crt

# Values of the Select `br_iss_taxation`.
TAXABLE = "Tributável"
NOT_SUBJECT = "Não Incidência"

FIELDS = (
	"br_iss_taxation",
	"br_service_municipality",
	"br_default_service_municipality",
	"br_iss_municipality",
	"br_iss_suspension",
	"br_iss_suspension_process",
	"br_iss_withheld",
	"br_iss_rate",
	"br_iss_rate_from_table",
	"br_iss_base",
	"br_iss_amount",
)
# What a return repeats from its invoice; base and amount follow the returned items.
RETURN_FIELDS = (
	"br_iss_taxation",
	"br_service_municipality",
	"br_iss_municipality",
	"br_iss_suspension",
	"br_iss_suspension_process",
	"br_iss_withheld",
	"br_iss_rate",
)
# Differences up to this value come from rounding each item.
TOLERANCE = 0.05


def set_simples_withholding(doc, method=None):
	"""`before_validate` hook for Sales Invoice: the effective ISS rate that a Simples Nacional company
	informs when the customer withholds it. Runs before ERPNext calculates the taxes, whose row follows it."""
	doc.flags.br_iss_rate_reason = None
	if doc.get("is_opening") == "Yes" or (doc.get("is_return") and doc.get("return_against")):
		return
	services = [row for row in doc.items if row.get("br_national_service")]
	company = frappe.get_cached_doc("Company", doc.company)
	situation = situation_from_crt(company.get("br_crt"))
	in_simples = situation and situation.option == ME_EPP and situation.iss_in_simples
	if not services or company.country != "Brazil" or not in_simples:
		return

	before = doc.get_doc_before_save()
	if not doc.br_iss_withheld or len({row.br_national_service for row in services}) > 1:
		# `validate_iss` clears the rate, and warns about the services that need separate invoices.
		doc.br_iss_rate = doc.br_iss_rate_from_table = 0
	elif not doc.br_iss_rate or (
		doc.br_iss_rate_from_table and (not before or before.br_iss_rate == doc.br_iss_rate)
	):
		annexes = {row.get("br_simples_annex") for row in services}
		doc.br_iss_rate, reason = get_withholding_rate(doc.company, annexes, get_final_date(doc))
		doc.flags.br_iss_rate_reason = reason
		# A calculated rate can be zero, as from 2033.
		doc.br_iss_rate_from_table = int(reason is None)
	else:
		doc.br_iss_rate_from_table = 0
	set_tax_rate(doc, company, before)


def get_final_date(doc):
	"""Date of the invoice after ERPNext replaces the one that the user did not set."""
	kept = doc.get("set_posting_time") or frappe.flags.in_import or doc.flags.from_restore
	return doc.posting_date if kept and doc.posting_date else nowdate()


def set_tax_rate(doc, company, before) -> None:
	"""Put the rate in the tax row that came from the template, or zero when the row has a previous rate
	that is no longer valid. Never creates a row; without a single row over the whole invoice,
	`compare_with_taxes` warns about the difference."""
	account = company.get("br_iss_expense_account")
	if not account:
		return
	load_taxes_template(doc)
	rows = [tax for tax in doc.taxes if tax.account_head == account]
	if len(rows) != 1 or rows[0].charge_type != "On Net Total":
		return
	if doc.br_iss_rate or doc.br_iss_rate_from_table:
		if all(row.get("br_national_service") for row in doc.items):
			rows[0].rate = -flt(doc.br_iss_rate)
	elif before and before.br_iss_withheld and before.br_iss_rate:
		if flt(rows[0].rate + before.br_iss_rate, 6) == 0:
			rows[0].rate = 0


def load_taxes_template(doc) -> None:
	"""ERPNext can add the rows of the template during `validate`, right before the totals: add them now, in
	the same way. The setting excludes the one that adds rows from the items."""
	if doc.get("taxes") or not doc.get("taxes_and_charges"):
		return
	if frappe.get_single_value("Accounts Settings", "add_taxes_from_taxes_and_charges_template"):
		doc.set_taxes_and_charges()


def validate_iss(doc, method=None):
	"""`validate` hook for Sales Invoice. Applies to companies in Brazil that invoice classified services."""
	if repeat_returned_invoice(doc):
		return
	services = get_services(doc)
	company = frappe.get_cached_doc("Company", doc.company)
	if not services or company.country != "Brazil" or doc.get("is_opening") == "Yes":
		for field in FIELDS:
			doc.set(field, None)
		return

	warnings = []
	service = services[0]
	location = frappe.get_cached_value("BR National Service", service, "iss_location")
	if len(services) > 1:
		warnings.append(
			_(
				"The invoice has services with different national tax codes, and an NFS-e has only one. The ISS was not calculated."
			)
		)
	if location == "No ISS":
		doc.br_iss_taxation = NOT_SUBJECT
	taxable = (doc.br_iss_taxation or TAXABLE) == TAXABLE
	doc.br_iss_taxation = doc.br_iss_taxation or TAXABLE
	if not taxable:
		doc.br_iss_suspension = None
	if not doc.br_iss_suspension:
		doc.br_iss_suspension_process = None
	elif not doc.br_iss_suspension_process:
		frappe.throw(_("Enter the number of the process that suspended the ISS"), title=_("Missing Process"))

	situation = situation_from_crt(company.get("br_crt"))
	validate_withholding(doc, company, situation, taxable)
	set_municipalities(doc, services, location, taxable)
	set_amounts(doc, company, situation, services, taxable, warnings)
	if warnings:
		frappe.msgprint(
			warnings if len(warnings) > 1 else warnings[0],
			title=_("Check the ISS"),
			indicator="orange",
			as_list=len(warnings) > 1,
		)


def repeat_returned_invoice(doc) -> bool:
	"""A return reverses the ISS of its invoice, whatever has changed since then in the rates, the
	addresses, the items or the Company. False when the invoice has no ISS to repeat."""
	if not (doc.get("is_return") and doc.get("return_against")):
		return False
	invoice = frappe.db.get_value(
		"Sales Invoice", doc.return_against, (*RETURN_FIELDS, "br_iss_base"), as_dict=True
	)
	# An invoice from before these fields has nothing to repeat.
	if not invoice or not invoice.br_iss_taxation:
		return False
	services = dict(
		frappe.get_all(
			"Sales Invoice Item",
			{"parent": doc.return_against, "parenttype": "Sales Invoice"},
			["name", "br_national_service"],
			as_list=True,
		)
	)
	for row in doc.items:
		if row.get("sales_invoice_item") in services:
			row.br_national_service = services[row.sales_invoice_item]
	doc.update({field: invoice[field] for field in RETURN_FIELDS})
	set_base_and_amount(doc, has_base=bool(invoice.br_iss_base))
	return True


def get_services(doc) -> list[str]:
	"""National codes of the items, without repetition."""
	return list(dict.fromkeys(row.br_national_service for row in doc.items if row.get("br_national_service")))


def validate_withholding(doc, company, situation, taxable: bool) -> None:
	"""The cases in which the NFS-e refuses withholding."""
	if not doc.br_iss_withheld:
		return
	if not taxable:
		reason = _("the taxation of the ISS is {0}").format(frappe.bold(_(doc.br_iss_taxation)))
	elif situation and situation.option == MEI:
		reason = _("{0} is a MEI").format(frappe.bold(doc.company))
	elif company.get("br_special_tax_regime"):
		reason = _("{0} has the special tax regime {1}").format(
			frappe.bold(doc.company), frappe.bold(_(company.br_special_tax_regime))
		)
	else:
		return
	frappe.throw(_("The ISS cannot be withheld: {0}").format(reason), title=_("Invalid ISS Withholding"))


def set_municipalities(doc, services: list[str], location: str, taxable: bool) -> None:
	"""Default municipality of service and, by art. 3 of LC 116, the one where the ISS is due."""
	default = get_default_municipality(doc)
	# A default follows the address and the service it came from; a chosen value is kept.
	if doc.br_service_municipality in (None, "", doc.br_default_service_municipality):
		doc.br_service_municipality = default
	doc.br_default_service_municipality = default

	if not taxable or len(services) > 1:
		doc.br_iss_municipality = None
	elif location == "Place of Service":
		doc.br_iss_municipality = doc.br_service_municipality
	elif location == "Customer Establishment":
		doc.br_iss_municipality = get_address_municipality(doc.customer_address)
	else:
		doc.br_iss_municipality = get_company_municipality(doc)


def get_default_municipality(doc) -> str | None:
	"""The customer's for a service taxed where it is provided, otherwise the company's."""
	services = get_services(doc)
	if not services:
		return None
	if frappe.get_cached_value("BR National Service", services[0], "iss_location") == "Place of Service":
		return get_address_municipality(doc.shipping_address_name or doc.customer_address)
	return get_company_municipality(doc)


def get_company_municipality(doc) -> str | None:
	"""Of the company address in the invoice, which can be a branch, or of the Company."""
	return (
		get_address_municipality(doc.company_address)
		or frappe.get_cached_value("Company", doc.company, "br_ibge_municipality_code")
		or None
	)


def get_address_municipality(address: str | None) -> str | None:
	if not address:
		return None
	country, code = frappe.db.get_value("Address", address, ["country", "br_ibge_municipality_code"]) or (
		None,
		None,
	)
	return code or None if country == "Brazil" else None


def set_amounts(doc, company, situation, services: list[str], taxable: bool, warnings: list[str]) -> None:
	"""Rate, base and amount of the ISS, and warnings about what is missing or differs from the taxes."""
	in_simples = bool(situation and situation.iss_in_simples)
	# A special regime has its own way to calculate the ISS.
	due_by_rate = taxable and len(services) == 1 and not company.get("br_special_tax_regime")
	rate_is_known = True
	if due_by_rate and (not in_simples or doc.br_iss_withheld):
		rate_is_known = set_rate(doc, services[0], in_simples, warnings)
	else:
		doc.br_iss_rate = doc.br_iss_rate_from_table = 0
	set_base_and_amount(doc, has_base=due_by_rate)

	if situation and rate_is_known and not doc.br_iss_suspension:
		if len(services) == 1 and not company.get("br_special_tax_regime"):
			compare_with_taxes(doc, company, in_simples, warnings)


def set_base_and_amount(doc, has_base: bool) -> None:
	base = sum(flt(row.base_net_amount) for row in doc.items if row.get("br_national_service"))
	doc.br_iss_base = flt(base, doc.precision("br_iss_base")) if has_base else 0
	doc.br_iss_amount = flt(doc.br_iss_base * flt(doc.br_iss_rate) / 100, doc.precision("br_iss_amount"))


def set_rate(doc, service: str, in_simples: bool, warnings: list[str]) -> bool:
	"""Set the rate; False when it is not known, which is not the same as a rate of 0% in the table."""
	rate = None
	if in_simples:
		# Set by `set_simples_withholding`, or typed.
		if doc.br_iss_rate_from_table:
			rate = doc.br_iss_rate
		elif not doc.br_iss_rate:
			if doc.flags.br_iss_rate_reason:
				warnings.append(
					_("The ISS rate was not calculated: {0}.").format(doc.flags.br_iss_rate_reason)
				)
			warnings.append(
				_("Enter the ISS rate: without it in the NFS-e, the customer withholds {0}%").format(MAX_RATE)
			)
	elif not doc.br_iss_municipality:
		doc.br_iss_rate = 0
		warnings.append(
			_(
				"The municipality where the ISS is due is unknown. Fill in the IBGE code in the address or the municipality of service."
			)
		)
	else:
		rate = get_iss_rate(doc.br_iss_municipality, service, doc.posting_date)
		if rate is None:
			clear_previous_rate(doc)
			warnings.append(
				_(
					"There is no ISS rate for service {0} in {1} on this date. Import it or add it in {2}."
				).format(
					frappe.bold(format_service(service)),
					frappe.bold(frappe.get_cached_value("BR Municipality", doc.br_iss_municipality, "title")),
					frappe.bold(_("BR ISS Rate")),
				)
			)
		else:
			doc.br_iss_rate = rate
	if not in_simples:
		doc.br_iss_rate_from_table = int(rate is not None)
	if not 0 <= flt(doc.br_iss_rate) <= MAX_RATE:
		frappe.throw(
			_("The ISS rate must be between 0% and {0}%").format(MAX_RATE), title=_("Invalid ISS Rate")
		)
	return rate is not None or bool(doc.br_iss_rate)


def clear_previous_rate(doc) -> None:
	"""Without a rate in the table, only a typed one is kept, while municipality and service do not change."""
	before = doc.get_doc_before_save()
	if before and before.br_iss_rate == doc.br_iss_rate:
		same_place = before.br_iss_municipality == doc.br_iss_municipality
		if before.br_iss_rate_from_table or not same_place or get_services(before) != get_services(doc):
			doc.br_iss_rate = 0


def compare_with_taxes(doc, company, in_simples: bool, warnings: list[str]) -> None:
	"""Warn when the taxes in the ISS accounts of the Company differ from the ISS calculated."""
	amount = flt(doc.br_iss_amount)
	expected = {
		"br_iss_expense_account": -amount,
		"br_iss_payable_account": 0 if in_simples or doc.br_iss_withheld else amount,
	}
	for field, value in expected.items():
		account = company.get(field)
		if not account:
			continue
		charged = sum(
			flt(tax.base_tax_amount_after_discount_amount) for tax in doc.taxes if tax.account_head == account
		)
		if abs(charged - value) > TOLERANCE:
			currency = company.default_currency
			warnings.append(
				_(
					"Account {0} has {1} in the taxes, but the ISS of this invoice requires {2}. Check the taxes template."
				).format(
					frappe.bold(account),
					fmt_money(charged, currency=currency),
					fmt_money(value, currency=currency),
				)
			)
