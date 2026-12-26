import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.validators.phone import format_phone

MOBILE = "+55 11 98765-4321"
LANDLINE = "+55 11 3000-0000"
INVALID = "valid Brazilian phone"


class TestPhoneRules(UnitTestCase):
	def test_formats(self):
		for typed, expected in (
			("11987654321", MOBILE),
			("(11) 98765-4321", MOBILE),
			(" 011 9 8765 4321 ", MOBILE),
			("0 15 11 98765-4321", MOBILE),
			("5511987654321", MOBILE),
			("+55-11987654321", MOBILE),
			(MOBILE, MOBILE),
			("1130000000", LANDLINE),
			("55999991234", "+55 55 99999-1234"),
			("08007220001", "0800 722 0001"),
			("40041234", "4004-1234"),
			("+1 212 555 0123", "+1 212 555 0123"),
			("+999 1", "+999 1"),
		):
			with self.subTest(typed=typed):
				self.assertEqual(format_phone(typed), (expected, False))

	def test_ninth_digit(self):
		for typed, expected in (
			("66 9624-0268", "+55 66 99624-0268"),
			("551187654321", "+55 11 98765-4321"),
			("5599991234", "+55 55 99999-1234"),
		):
			with self.subTest(typed=typed):
				self.assertEqual(format_phone(typed), (expected, True))

	def test_invalid(self):
		for typed in (
			"98765-4321",
			"(20) 98765-4321",
			"(20) 8765-4321",
			"11 88765-4321",
			"11 3000-0000 ramal 12",
			"11 3000-0000 #12",
			"11 3000-0000, 11 3000-0001",
			"00 55 11 98765-4321",
			"+55 11 1234",
			"190",
			"-",
		):
			with self.subTest(typed=typed):
				self.assertEqual(format_phone(typed), (None, False))


class TestPhones(IntegrationTestCase):
	def setUp(self):
		frappe.db.set_single_value("System Settings", "country", "Brazil")
		frappe.clear_messages()

	def new(self, doctype, **values):
		return frappe.get_doc({"doctype": doctype, **values})

	def address(self, **values):
		return self.new(
			"Address",
			**{
				"address_title": frappe.generate_hash(length=8),
				"address_type": "Billing",
				"address_line1": "Rua de Teste",
				"city": "São Paulo",
				"country": "Brazil",
				**values,
			},
		)

	def contact(self, *phones, **values):
		return self.new(
			"Contact",
			first_name=frappe.generate_hash(length=8),
			phone_nos=[{"phone": phone} if isinstance(phone, str) else phone for phone in phones],
			**values,
		)

	def phones(self, contact):
		return [row.phone for row in frappe.get_doc("Contact", contact).phone_nos]

	def test_address(self):
		self.assertEqual(self.address(phone="11987654321").insert().phone, MOBILE)
		self.assertEqual(
			self.address(phone="212 555 0123", country="United States").insert().phone, "212 555 0123"
		)
		self.assertEqual(self.address(phone="+5511987654321", country="United States").insert().phone, MOBILE)
		with self.assertRaisesRegex(frappe.ValidationError, INVALID):
			self.address(phone="98765-4321").insert()

	def test_company(self):
		company = self.new(
			"Company", company_name="Brazil Test Company", country="Brazil", phone_no="1130000000"
		)
		company.run_method("before_validate")
		self.assertEqual(company.phone_no, LANDLINE)

	def test_ninth_digit_alert(self):
		self.address(phone="66 9624-0268").insert()
		message = frappe.message_log[-1]
		self.assertIn("+55 66 99624-0268", message.message)
		self.assertTrue(message.alert)

	def test_unchanged_number_does_not_block(self):
		address = self.address().insert()
		address.db_set("phone", "98765-4321")
		address.reload()
		address.address_line1 = "Outra Rua"
		address.save()
		self.assertEqual(address.phone, "98765-4321")
		address.phone = "98765-4322"
		with self.assertRaisesRegex(frappe.ValidationError, INVALID):
			address.save()

	def test_contact(self):
		contact = self.contact({"phone": "11987654321", "is_primary_mobile_no": 1}, "0800 722 0001").insert()
		self.assertEqual(contact.mobile_no, MOBILE)
		self.assertEqual(self.phones(contact.name), [MOBILE, "0800 722 0001"])
		contact.append("phone_nos", {"phone": "123"})
		with self.assertRaisesRegex(frappe.ValidationError, INVALID):
			contact.save()

	def test_contact_country(self):
		address = self.address(country="United States").insert()
		supplier = self.new(
			"Supplier", supplier_name=frappe.generate_hash(length=8), country="United States"
		).insert()
		links = [{"link_doctype": "Supplier", "link_name": supplier.name}]
		for values in ({"address": address.name}, {"links": links}):
			contact = self.contact("212 555 0123", **values).insert()
			self.assertEqual(self.phones(contact.name), ["212 555 0123"])

	def test_repeated_number_is_merged(self):
		contact = self.contact("11987654321", {"phone": "1130000000", "is_primary_phone": 1}).insert()
		contact.append("phone_nos", {"phone": "(11) 98765-4321", "is_primary_mobile_no": 1})
		contact.save()
		self.assertEqual(self.phones(contact.name), [MOBILE, LANDLINE])
		self.assertEqual((contact.phone, contact.mobile_no), (LANDLINE, MOBILE))

	def test_user_is_never_blocked_or_changed(self):
		user = self.new(
			"User",
			email=f"{frappe.generate_hash(length=8)}@example.com",
			first_name="Test",
			phone="4321",
			mobile_no="11987654321",
			send_welcome_email=0,
		).insert()
		contact = frappe.db.get_value("Contact", {"user": user.name})
		self.assertEqual(self.phones(contact), ["4321", "11987654321"])
		supplier = self.new(
			"Supplier", supplier_name=frappe.generate_hash(length=8), country="Brazil"
		).insert()
		doc = frappe.get_doc("Contact", contact)
		doc.append("links", {"link_doctype": "Supplier", "link_name": supplier.name})
		doc.save()
		self.assertEqual(self.phones(contact), ["4321", MOBILE])
		user.reload().save()
		self.assertEqual(user.mobile_no, "11987654321")
		self.assertEqual(self.phones(contact), ["4321", MOBILE])

	def test_lead_and_its_contact(self):
		frappe.db.set_single_value("CRM Settings", "auto_creation_of_contact", 1)
		for country, typed, expected in (
			("Brazil", "11987654321", MOBILE),
			# Would also be a valid number in Rio de Janeiro.
			("United States", "212 555 0123", "212 555 0123"),
		):
			with self.subTest(country=country):
				lead = self.new(
					"Lead", first_name=frappe.generate_hash(length=8), country=country, mobile_no=typed
				).insert()
				contact = frappe.db.get_value(
					"Dynamic Link", {"parenttype": "Contact", "link_name": lead.name}, "parent"
				)
				self.assertEqual(self.phones(contact), [expected])
				self.assertEqual(lead.reload().mobile_no, expected)
		with self.assertRaisesRegex(frappe.ValidationError, INVALID):
			self.new("Lead", first_name="Test", country="Brazil", whatsapp_no="98765-4321").insert()

	def test_party_quick_entry(self):
		address = {"address_line1": "Rua de Teste", "city": "São Paulo"}
		for doctype in ("Customer", "Supplier"):
			field = frappe.scrub(doctype)
			for country, typed, expected in (
				("Brazil", "11987654321", MOBILE),
				("United States", "212 555 0123", "212 555 0123"),
			):
				with self.subTest(doctype=doctype, country=country):
					party = self.new(
						doctype,
						**{f"{field}_name": frappe.generate_hash(length=8)},
						**address,
						country=country,
						mobile_no=typed,
					).insert()
					self.assertEqual(party.reload().mobile_no, expected)
					self.assertEqual(self.phones(party.get(f"{field}_primary_contact")), [expected])
