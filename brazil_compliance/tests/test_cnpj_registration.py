import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, getdate, today

from brazil_compliance.validators.cnpj_registration import FIELDS, search_head_offices
from brazil_compliance.validators.tax_id import CNPJ_WEIGHTS, check_digit, format_tax_id

ROOT, OTHER_ROOT = "9ZTESTE1", "9ZTESTE2"


def cnpj(order, root=ROOT):
	base = f"{root}{order:04}"
	base += str(check_digit(base, CNPJ_WEIGHTS[1:]))
	return format_tax_id(base + str(check_digit(base, CNPJ_WEIGHTS)))


class TestCNPJRegistration(IntegrationTestCase):
	def tearDown(self):
		# The framework only rolls back after the class, and head offices of other tests would match.
		frappe.db.rollback()

	def customer(self, tax_id, establishment_type=None, **values):
		return frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": f"Brazil Test {frappe.generate_hash(length=8)}",
				"tax_id": tax_id,
				"br_establishment_type": establishment_type,
				**values,
			}
		)

	def head_office_of(self, customer):
		return frappe.db.get_value("Customer", customer.name, "br_head_office")

	def test_fields_are_optional_and_stored(self):
		self.assertTrue(self.customer(cnpj(1)).insert().name)
		values = {
			"br_opening_date": "2001-02-03",
			"br_registration_status": "Baixada",
			"br_registration_status_date": today(),
		}
		customer = self.customer(cnpj(1), "Matriz", **values).insert().reload()
		self.assertEqual(customer.br_registration_status, "Baixada")
		self.assertEqual(customer.br_opening_date, getdate("2001-02-03"))
		self.assertFalse(customer.disabled)

	def test_a_cnpj_is_required(self):
		for tax_id in ("529.982.247-25", None, "123"):
			for values in ({"br_registration_status": "Ativa"}, {"br_establishment_type": "Matriz"}):
				with (
					self.subTest(tax_id=tax_id, values=values),
					self.assertRaisesRegex(frappe.ValidationError, "require a valid CNPJ"),
				):
					self.customer(tax_id, **values).insert()

	def test_invalid_values(self):
		for values, message in (
			({"br_opening_date": add_days(today(), 1)}, "in the future"),
			({"br_registration_status_date": add_days(today(), 1)}, "in the future"),
			({"br_registration_status": "Outra"}, "Outra"),
		):
			with self.subTest(values=values), self.assertRaisesRegex(frappe.ValidationError, message):
				self.customer(cnpj(1), **values).insert()

	def test_branch_finds_its_head_office(self):
		branch = self.customer(cnpj(2), "Filial").insert()
		self.assertFalse(branch.br_head_office)
		self.customer(cnpj(1, OTHER_ROOT), "Matriz").insert()
		self.assertFalse(self.head_office_of(branch))
		# Without an address the tax ID is stored as typed.
		head_office = self.customer(cnpj(1).replace(".", "").lower(), "Matriz").insert()
		self.assertEqual(self.head_office_of(branch), head_office.name)
		self.assertEqual(self.customer(cnpj(3), "Filial").insert().br_head_office, head_office.name)

	def test_head_office_is_found_whatever_its_separators(self):
		for root, before, inside in ((OTHER_ROOT, ".", ""), (None, "", " ")):
			with self.subTest(before=before, inside=inside):
				head_id, branch_id = (cnpj(order, root) if root else cnpj(order) for order in (1, 2))
				head_office = self.customer(f"{before}{head_id[:4]}{inside}{head_id[4:]}", "Matriz").insert()
				self.assertEqual(self.customer(branch_id, "Filial").insert().br_head_office, head_office.name)

	def test_head_office_search_accepts_only_the_same_root(self):
		def search(tax_id, customer=None):
			filters = {"tax_id": tax_id, "customer": customer}
			return [row[0] for row in search_head_offices("Customer", "", "name", 0, 20, filters)]

		head_office = self.customer(f".{cnpj(1)}", "Matriz").insert()
		self.customer(cnpj(1, OTHER_ROOT), "Matriz").insert()
		self.assertEqual(search(cnpj(2)), [head_office.name])
		self.assertEqual(search(cnpj(1), head_office.name), [])
		self.assertEqual(search(""), [])

	def test_two_possible_head_offices_are_left_to_the_user(self):
		first = self.customer(cnpj(1), "Matriz").insert()
		self.customer(cnpj(1), "Matriz").insert()
		branch = self.customer(cnpj(2), "Filial").insert()
		self.assertFalse(branch.br_head_office)
		branch.br_head_office = first.name
		branch.save()
		self.assertEqual(self.head_office_of(branch), first.name)

	def test_invalid_head_office(self):
		branch = self.customer(cnpj(2), "Filial").insert()
		other = self.customer(cnpj(1, OTHER_ROOT), "Matriz").insert()
		for name in (branch.name, other.name, self.customer(cnpj(4)).insert().name):
			with self.subTest(name=name), self.assertRaisesRegex(frappe.ValidationError, "same CNPJ root"):
				self.customer(cnpj(3), "Filial", br_head_office=name).insert()
		self.assertFalse(self.customer(cnpj(1), "Matriz", br_head_office=other.name).insert().br_head_office)

	def test_head_office_with_branches_cannot_stop_being_one(self):
		head_office = self.customer(cnpj(1), "Matriz").insert()
		branch = self.customer(cnpj(2), "Filial").insert()
		for values in ({"br_establishment_type": "Filial"}, {"tax_id": cnpj(1, OTHER_ROOT)}):
			with self.subTest(values=values), self.assertRaisesRegex(frappe.ValidationError, branch.name):
				frappe.get_doc("Customer", head_office.name).update(values).save()
		# The branch becomes the head office.
		branch.update({"br_establishment_type": "Matriz"}).save()
		self.assertFalse(self.head_office_of(branch))
		head_office.reload().update({"br_establishment_type": "Filial"}).save()
		self.assertEqual(head_office.br_head_office, branch.name)

	def test_lookup_of_another_root_drops_the_head_office(self):
		head_office = self.customer(cnpj(1), "Matriz").insert()
		branch = self.customer(cnpj(2), "Filial").insert()
		lookup = {"br_lookup_source": "Test", "br_lookup_date": "2026-12-22 10:00:00"}
		branch.update({"tax_id": cnpj(3), **lookup}).save()
		self.assertEqual(branch.br_head_office, head_office.name)
		branch.update(
			{"tax_id": cnpj(2, OTHER_ROOT), **lookup, "br_lookup_date": "2026-12-22 11:00:00"}
		).save()
		self.assertEqual((branch.br_establishment_type, branch.br_head_office), ("Filial", None))

	def test_new_tax_id_clears_the_registration(self):
		values = {
			"br_opening_date": "2001-02-03",
			"br_registration_status": "Ativa",
			"br_registration_status_date": "2005-11-03",
		}
		customer = self.customer(cnpj(1), "Matriz", **values).insert()
		customer.update({"tax_id": cnpj(1).replace(".", ""), "br_registration_status": "Ativa"}).save()
		self.assertEqual(customer.br_registration_status, "Ativa")
		customer.update({"tax_id": cnpj(1, OTHER_ROOT), "br_registration_status": "Baixada"}).save()
		self.assertEqual([customer.get(field) for field in FIELDS], [None, None, None, "Baixada", None])
		# A lookup of the new CNPJ may find the same values.
		customer.update(
			{"tax_id": cnpj(1), "br_lookup_source": "Test", "br_lookup_date": "2026-12-22 10:00:00"}
		)
		customer.save()
		self.assertEqual(customer.br_registration_status, "Baixada")
		customer.update({"tax_id": "529.982.247-25"}).save()
		self.assertFalse(any(customer.get(field) for field in FIELDS))
