import frappe
from frappe.desk.search import search_link
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.municipalities import read_snapshot, search_municipalities, sync_municipalities


class TestMunicipalitySnapshot(UnitTestCase):
	def test_snapshot_has_all_unique_municipalities_and_consistent_states(self):
		snapshot = read_snapshot()
		municipalities = snapshot["municipalities"]
		self.assertEqual(len(municipalities), 5571)
		self.assertEqual(len({municipality["code"] for municipality in municipalities}), 5571)
		self.assertEqual(len({municipality["state"] for municipality in municipalities}), 27)
		self.assertIn(
			{"code": "3550308", "name": "São Paulo", "state": "SP"},
			municipalities,
		)
		self.assertIn(
			{"code": "5101837", "name": "Boa Esperança do Norte", "state": "MT"},
			municipalities,
		)


class TestMunicipalityCatalog(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def test_snapshot_is_loaded_idempotently(self):
		frappe.db.delete("BR Municipality", {"name": "3550308"})
		first_sync = sync_municipalities()
		self.assertEqual(
			first_sync,
			{"inserted": 1, "updated": 0, "deleted": 0, "unchanged": 5570},
		)
		second_sync = sync_municipalities()
		self.assertEqual(
			second_sync,
			{"inserted": 0, "updated": 0, "deleted": 0, "unchanged": 5571},
		)
		self.assertEqual(frappe.db.count("BR Municipality"), 5571)
		self.assertEqual(frappe.db.get_value("BR Municipality", "3550308", "municipality_name"), "São Paulo")

	def test_municipality_doctype_rejects_a_mismatched_state(self):
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{
					"doctype": "BR Municipality",
					"municipality_code": "3550308",
					"municipality_name": "São Paulo",
					"state": "RJ",
					"snapshot_version": "test",
					"reference_date": "2026-12-21",
				}
			).insert(ignore_permissions=True)

	def test_search_shows_the_exact_name_first(self):
		for text, expected in (
			("Brasília", "Brasília/DF"),
			("campinas", "Campinas/SP"),
			("Sao Paulo", "São Paulo/SP"),
			("Bonito/PA", "Bonito/PA"),
			("3550308", "São Paulo/SP"),
		):
			with self.subTest(text=text):
				rows = search_municipalities("BR Municipality", text, "name", 0, 10, {})
				self.assertEqual(rows[0][1], expected)
		rows = search_municipalities("BR Municipality", "Bonito", "name", 0, 10, {"state": "PA"})
		self.assertEqual([row[1] for row in rows], ["Bonito/PA"])
		# The link fields use it without a query of their own.
		self.assertEqual(search_link("BR Municipality", "Campinas")[0]["label"], "Campinas/SP")

	def test_official_table_is_read_only(self):
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "municipality@example.com",
				"first_name": "Municipality",
				"send_welcome_email": 0,
				"roles": [{"role": "System Manager"}],
			}
		).insert()
		for action in ("create", "write", "delete"):
			self.assertFalse(frappe.has_permission("BR Municipality", action, user=user.name))
		self.assertTrue(frappe.has_permission("BR Municipality", "read", user=user.name))
