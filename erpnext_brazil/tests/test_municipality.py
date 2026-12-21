import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from erpnext_brazil.municipalities import read_snapshot, sync_municipalities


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
