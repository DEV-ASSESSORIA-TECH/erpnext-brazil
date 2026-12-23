"""ISS of sales invoices: where it is due, its rate and amount. Taxes come from the native templates."""

import frappe
from frappe import _
from frappe.utils import flt, fmt_money

from erpnext_brazil.iss_rates import MAX_RATE, get_iss_rate
from erpnext_brazil.simples_nacional import MEI, situation_from_crt

# Values of the Select `br_iss_taxation`.
TAXABLE = "Tributável"
NOT_SUBJECT = "Não Incidência"

FIELDS = (
	"br_iss_taxation",
	"br_service_municipality",
	"br_iss_municipality",
	"br_iss_suspension",
	"br_iss_suspension_process",
	"br_iss_withheld",
	"br_iss_rate",
	"br_iss_base",
	"br_iss_amount",
)
# What a return repeats from its invoice; the rest is calculated.
RETURN_FIELDS = (
	"br_iss_taxation",
	"br_service_municipality",
	"br_iss_suspension",
	"br_iss_suspension_process",
	"br_iss_withheld",
	"br_iss_rate",
)
# Differences up to this value come from rounding each item.
TOLERANCE = 0.05


def validate_iss(doc, method=None):
	"""`validate` hook for Sales Invoice. Applies to companies in Brazil that invoice classified services."""
	services = get_services(doc)
	company = frappe.get_cached_doc("Company", doc.company)
	if not services or company.country != "Brazil" or doc.get("is_opening") == "Yes":
		for field in FIELDS:
			doc.set(field, None)
		return

	copy_from_returned_invoice(doc)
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


def copy_from_returned_invoice(doc) -> None:
	"""A return reverses the ISS of its invoice, even when the rate has changed since then."""
	if not (doc.get("is_return") and doc.get("return_against")):
		return
	invoice = frappe.db.get_value("Sales Invoice", doc.return_against, RETURN_FIELDS, as_dict=True)
	# An invoice from before these fields has nothing to repeat.
	if invoice and invoice.br_iss_taxation:
		doc.update(invoice)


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
	before = doc.get_doc_before_save()
	if before and before.get("br_service_municipality") == doc.br_service_municipality:
		# A default follows the address and the service it came from; a chosen value is kept.
		if get_default_municipality(before) == doc.br_service_municipality:
			doc.br_service_municipality = default
	doc.br_service_municipality = doc.br_service_municipality or default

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
	if due_by_rate and (not in_simples or doc.br_iss_withheld):
		set_rate(doc, services[0], in_simples, warnings)
	else:
		doc.br_iss_rate = 0

	doc.br_iss_base = (
		flt(
			sum(flt(row.base_net_amount) for row in doc.items if row.get("br_national_service")),
			doc.precision("br_iss_base"),
		)
		if due_by_rate
		else 0
	)
	doc.br_iss_amount = flt(doc.br_iss_base * flt(doc.br_iss_rate) / 100, doc.precision("br_iss_amount"))

	rate_is_missing = due_by_rate and not doc.br_iss_rate and (not in_simples or doc.br_iss_withheld)
	if situation and not rate_is_missing and not doc.br_iss_suspension:
		if len(services) == 1 and not company.get("br_special_tax_regime"):
			compare_with_taxes(doc, company, in_simples, warnings)


def set_rate(doc, service: str, in_simples: bool, warnings: list[str]) -> None:
	if in_simples:
		# The effective rate of the DAS, informed by the company.
		if not doc.br_iss_rate:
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
	elif not (doc.get("is_return") and doc.br_iss_rate):
		# A return keeps the rate of the invoice.
		rate = get_iss_rate(doc.br_iss_municipality, service, doc.posting_date)
		if rate is None:
			clear_previous_rate(doc)
			warnings.append(
				_(
					"There is no ISS rate for service {0} in {1} on this date. Import it or add it in {2}."
				).format(
					frappe.bold(service),
					frappe.bold(
						frappe.get_cached_value(
							"BR Municipality", doc.br_iss_municipality, "municipality_name"
						)
					),
					frappe.bold(_("BR ISS Rate")),
				)
			)
		else:
			doc.br_iss_rate = rate
	if not 0 <= flt(doc.br_iss_rate) <= MAX_RATE:
		frappe.throw(
			_("The ISS rate must be between 0% and {0}%").format(MAX_RATE), title=_("Invalid ISS Rate")
		)


def clear_previous_rate(doc) -> None:
	"""Without a rate in the table, a typed one is kept while municipality and service do not change."""
	before = doc.get_doc_before_save()
	if before and before.br_iss_rate == doc.br_iss_rate:
		if (before.br_iss_municipality, get_services(before)) != (doc.br_iss_municipality, get_services(doc)):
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
