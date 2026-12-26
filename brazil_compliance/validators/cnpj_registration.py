"""Registration data of a Customer's CNPJ: head office or branch, opening date and registration status."""

import frappe
from frappe import _
from frappe.utils import get_link_to_form, getdate

from brazil_compliance.validators.tax_id import is_valid_cnpj, normalize

HEAD_OFFICE = "Matriz"
BRANCH = "Filial"
FIELDS = (
	"br_establishment_type",
	"br_head_office",
	"br_opening_date",
	"br_registration_status",
	"br_registration_status_date",
)


def get_root(tax_id: str) -> str:
	"""The part of a CNPJ shared by the head office and its branches."""
	return normalize(tax_id)[:8]


def validate_registration(doc, method=None):
	"""`validate` hook for Customer. Runs after `clear_outdated_lookup`."""
	before = doc.get_doc_before_save()
	if before and normalize(before.tax_id) != normalize(doc.tax_id):
		clear_previous_registration(doc, before)
	if doc.get("br_establishment_type") != BRANCH:
		doc.br_head_office = None

	if any(doc.get(field) for field in FIELDS):
		if not is_valid_cnpj(doc.tax_id):
			frappe.throw(
				_(
					"Establishment type, opening date and registration status require a valid CNPJ in {0}"
				).format(frappe.bold(_("Tax ID"))),
				title=_("Invalid CNPJ"),
			)
		for field in ("br_opening_date", "br_registration_status_date"):
			if doc.get(field) and getdate(doc.get(field)) > getdate():
				frappe.throw(
					_("{0} cannot be in the future").format(frappe.bold(_(doc.meta.get_label(field))))
				)

	if doc.get("br_establishment_type") == BRANCH:
		if doc.br_head_office:
			validate_head_office(doc)
		else:
			doc.br_head_office = find_head_office(doc)
	if before and before.get("br_establishment_type") == HEAD_OFFICE:
		check_linked_branches(doc, before)


def clear_previous_registration(doc, before):
	"""The registration describes the previous CNPJ, except what this save changes or a new lookup found."""
	fields = FIELDS
	if doc.get("br_lookup_date"):
		# `clear_outdated_lookup` keeps the date only when the lookup is of the new CNPJ. A lookup never
		# finds the head office, so a link to one with another root is of the previous CNPJ.
		same_root = get_root(before.tax_id) == get_root(doc.tax_id)
		fields = () if same_root else ("br_head_office",)
	for field in fields:
		value, previous = doc.get(field), before.get(field)
		if field.endswith("_date"):
			value, previous = value and getdate(value), previous and getdate(previous)
		if value == previous:
			doc.set(field, None)


def validate_head_office(doc):
	head_office = frappe.db.get_value(
		"Customer", doc.br_head_office, ["tax_id", "br_establishment_type"], as_dict=True
	)
	# The framework reports a missing Customer.
	if head_office and (
		doc.br_head_office == doc.name
		or head_office.br_establishment_type != HEAD_OFFICE
		or get_root(head_office.tax_id) != get_root(doc.tax_id)
	):
		frappe.throw(
			_(
				"{0} is not the head office of this branch: it must be a head office with the same CNPJ root"
			).format(get_link_to_form("Customer", doc.br_head_office)),
			title=_("Invalid Head Office"),
		)


def get_establishments(tax_id: str, filters: dict) -> list[str]:
	"""Customers matching `filters` with the CNPJ root of `tax_id`, whatever separators it was stored with."""
	root = get_root(tax_id)
	pattern = "%".join(["", *root, ""])
	customers = frappe.get_all(
		"Customer", filters={**filters, "tax_id": ["like", pattern]}, fields=["name", "tax_id"]
	)
	return [customer.name for customer in customers if get_root(customer.tax_id) == root]


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def search_head_offices(doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: dict):
	"""Link query of `br_head_office`: the head offices that the validation accepts."""
	filters = filters or {}
	if not is_valid_cnpj(filters.get("tax_id")):
		return []
	found = get_establishments(filters["tax_id"], {"br_establishment_type": HEAD_OFFICE})
	names = [name for name in found if name != filters.get("customer")]
	if not names:
		return []
	return frappe.get_list(
		"Customer",
		filters={"name": ["in", names]},
		or_filters={"name": ["like", f"%{txt}%"], "customer_name": ["like", f"%{txt}%"]},
		fields=["name", "customer_name", "tax_id"],
		order_by="customer_name",
		start=start,
		limit=page_len,
		as_list=True,
	)


def find_head_office(doc) -> str | None:
	"""The head office of a branch, when only one Customer can be it."""
	found = [
		name
		for name in get_establishments(doc.tax_id, {"br_establishment_type": HEAD_OFFICE})
		if name != doc.name
	]
	return found[0] if len(found) == 1 else None


def check_linked_branches(doc, before):
	if doc.br_establishment_type == HEAD_OFFICE and get_root(doc.tax_id) == get_root(before.tax_id):
		return
	branches = frappe.get_all("Customer", filters={"br_head_office": doc.name}, pluck="name", order_by="name")
	if branches:
		frappe.throw(
			_("This customer is the head office of the branches below. Change their head office first.")
			+ "<br><br>"
			+ "<br>".join(get_link_to_form("Customer", branch) for branch in branches),
			title=_("Head Office in Use"),
		)


def link_branches(doc, method=None):
	"""`on_update` hook for Customer: a new head office is linked to the branches that have none."""
	if doc.get("br_establishment_type") != HEAD_OFFICE:
		return
	before = doc.get_doc_before_save()
	if (
		before
		and before.get("br_establishment_type") == HEAD_OFFICE
		and get_root(before.tax_id) == get_root(doc.tax_id)
	):
		return
	if get_establishments(doc.tax_id, {"br_establishment_type": HEAD_OFFICE}) != [doc.name]:
		return
	for branch in get_establishments(
		doc.tax_id, {"br_establishment_type": BRANCH, "br_head_office": ["is", "not set"]}
	):
		frappe.db.set_value("Customer", branch, "br_head_office", doc.name)
