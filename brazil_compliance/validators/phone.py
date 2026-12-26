"""Brazilian phone numbers of Address, Company, Contact and Lead, with the numbering plan in `phonenumbers`."""

import re

import frappe
import phonenumbers
from frappe import _
from phonenumbers import PhoneNumberFormat, PhoneNumberType

from brazil_compliance.validators.customer import get_customer_address

BRAZIL = 55
# Phone fields of the DocTypes whose own country decides.
FIELDS = {
	"Address": ("phone",),
	"Company": ("phone_no",),
	"Lead": ("phone", "mobile_no", "whatsapp_no"),
}
# 0800, 0300, 4004 and similar numbers do not work with the country code.
GEOGRAPHIC_TYPES = {PhoneNumberType.FIXED_LINE, PhoneNumberType.MOBILE, PhoneNumberType.FIXED_LINE_OR_MOBILE}
# Mobile number from before the ninth digit: area code and 8 digits. 7 is left out: it still has 8-digit numbers.
OLD_MOBILE = re.compile(r"\d{2}[689]\d{7}")
FOUND_PHONE_KEY = "br_lookup:phone:"
FOUND_PHONE_SECONDS = 24 * 60 * 60


def format_phone(value: str) -> tuple[str | None, bool]:
	"""The number in its stored format, None if invalid, and whether the ninth digit was added.

	`66 99624-0268` -> `+55 66 99624-0268`; `08007220001` -> `0800 722 0001`. A number is Brazilian unless it
	starts with the `+` of another country, which returns it as typed.
	"""
	value = value.strip()
	if value.startswith("+") and not re.sub(r"\D", "", value).startswith(str(BRAZIL)):
		return value, False
	# The library reads letters as the digits of a keypad.
	if any(character.isalpha() for character in value):
		return None, False
	try:
		number = phonenumbers.parse(value, "BR")
	except phonenumbers.NumberParseException:
		return None, False
	if number.country_code != BRAZIL or number.extension:
		return None, False

	completed = False
	if not phonenumbers.is_valid_number(number):
		national = phonenumbers.national_significant_number(number)
		if not OLD_MOBILE.fullmatch(national):
			return None, False
		number = phonenumbers.parse(f"+{BRAZIL}{national[:2]}9{national[2:]}")
		if not phonenumbers.is_valid_number(number):
			return None, False
		completed = True
	geographic = phonenumbers.number_type(number) in GEOGRAPHIC_TYPES
	style = PhoneNumberFormat.INTERNATIONAL if geographic else PhoneNumberFormat.NATIONAL
	return phonenumbers.format_number(number, style), completed


def accept_found_phone(phone: str) -> None:
	"""Let a number returned by a lookup be saved even if invalid: the public registration has old and wrong ones."""
	frappe.cache.set_value(f"{FOUND_PHONE_KEY}{phone}", 1, expires_in_sec=FOUND_PHONE_SECONDS)


def normalize_phone(value: str, country: str | None, strict: bool = True) -> str:
	"""The number to store. An invalid Brazilian number raises, or is kept if not `strict` or if a lookup found it.

	Without `+`, the number belongs to `country`; numbers of other countries are kept as typed.
	"""
	if country != "Brazil" and not value.strip().startswith("+"):
		return value
	phone, completed = format_phone(value)
	if phone:
		if completed and strict:
			alert(_("Ninth digit added: {0}").format(frappe.bold(phone)))
		return phone
	if not strict:
		return value
	if frappe.cache.get_value(f"{FOUND_PHONE_KEY}{value}"):
		alert(_("Check the phone {0}: it was kept as registered in the CNPJ").format(frappe.bold(value)))
		return value
	frappe.throw(
		_(
			"{0} is not a valid Brazilian phone number. Enter a single number with its area code (DDD), without extension. For another country, start with + and the country code."
		).format(frappe.bold(frappe.utils.escape_html(value))),
		title=_("Invalid Phone Number"),
	)


def alert(message: str) -> None:
	frappe.msgprint(message, indicator="orange", alert=True)


def get_default_country() -> str:
	return frappe.db.get_single_value("System Settings", "country") or "Brazil"


def normalize_fields(doc, fields, country: str | None) -> None:
	"""Normalize the phones that are new or changed, so that an old number never blocks another edit."""
	before = doc.get_doc_before_save()
	for field in fields:
		value = doc.get(field)
		if value and not (before and before.get(field) == value):
			doc.set(field, normalize_phone(value, country))


def validate_phones(doc, method=None):
	"""`before_validate` hook for Address, Company and Lead."""
	if not doc.flags.ignore_validate:
		normalize_fields(doc, FIELDS[doc.doctype], doc.get("country") or get_default_country())


def validate_party_phone(doc, method=None):
	"""`before_validate` hook for Customer and Supplier: the mobile number typed in quick entry.

	ERPNext creates the primary Contact from it after saving. With a Contact, the field only shows its number.
	"""
	if doc.flags.ignore_validate or doc.get(f"{frappe.scrub(doc.doctype)}_primary_contact"):
		return
	if doc.doctype == "Customer":
		country = (get_customer_address(doc) or {}).get("country")
		# The Contact is created before the address, when the country is not in the database yet.
		if doc.name and country:
			frappe.flags.setdefault("br_customer_countries", {})[doc.name] = country
	else:
		country = doc.get("country")
	normalize_fields(doc, ("mobile_no",), country or get_default_country())


def validate_contact_phones(doc, method=None):
	"""`before_validate` hook for Contact, before Frappe copies the primary numbers from the table.

	Contacts saved by the system, not by a person, are copies of a User, a Lead or an external service: an
	invalid number is kept, because refusing it would block the source. Without links their country is still
	unknown, so the numbers wait for the first link. A Lead creates its Contact that way.
	"""
	if doc.flags.ignore_validate or not doc.phone_nos:
		return
	by_system = bool(doc.flags.ignore_permissions)
	linked = bool(doc.links or doc.address)
	if by_system and not linked:
		return

	before = doc.get_doc_before_save()
	known = {row.phone for row in before.phone_nos} if before else set()
	first_link = bool(before and linked and not (before.links or before.address))
	country = get_contact_country(doc)
	added = []
	for row in doc.phone_nos:
		if not row.phone:
			continue
		changed = row.phone not in known
		if changed or first_link:
			row.phone = normalize_phone(row.phone, country, strict=changed and not by_system)
		if changed:
			added.append(row)
	remove_repeated_phones(doc, added)


def remove_repeated_phones(doc, added: list) -> None:
	"""Merge added rows into the row that has the same number.

	Frappe and ERPNext compare numbers as typed, so they add again one that is stored in another format.
	"""
	rows = {}
	for row in sorted(doc.phone_nos, key=lambda row: row in added):
		if not row.phone:
			continue
		number = format_phone(row.phone)[0] or row.phone
		kept = rows.setdefault(number, row)
		if kept is not row and row in added:
			for field in ("is_primary_phone", "is_primary_mobile_no"):
				kept.set(field, kept.get(field) or row.get(field))
			doc.remove(row)


def get_contact_country(doc) -> str:
	"""Country of the Contact's address, else of the first linked record that has one, else the site's."""
	if doc.address and (country := frappe.db.get_value("Address", doc.address, "country")):
		return country
	for link in doc.links:
		if link.link_doctype == "Customer":
			customer = frappe.db.get_value(
				"Customer", link.link_name, ["name", "customer_primary_address"], as_dict=True
			)
			address = get_customer_address(customer) if customer else None
			country = address.country if address else None
			country = country or (frappe.flags.br_customer_countries or {}).get(link.link_name)
		elif link.link_doctype in ("Company", "Supplier", "Lead"):
			country = frappe.db.get_value(link.link_doctype, link.link_name, "country")
		else:
			continue
		if country:
			return country
	return get_default_country()
