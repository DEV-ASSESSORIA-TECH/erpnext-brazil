import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.services import (
	format_nbs,
	format_service,
	read_nbs,
	read_services,
	search_nbs,
	sync_services,
)

SOFTWARE = "010101"
SOFTWARE_NBS = "115021000"
SERVICES, NBS = 338, 917


class TestServiceSnapshots(UnitTestCase):
	def test_services(self):
		services = {service["code"]: service for service in read_services()["services"]}
		self.assertEqual(len(services), SERVICES)
		# LC 116/2003 has 200 items in force; 99.01 is for services without ISS.
		self.assertEqual(len({service["service_item"] for service in services.values()}), 201)
		for code, location in (
			(SOFTWARE, "Provider Establishment"),
			("050201", "Provider Establishment"),
			("070201", "Place of Service"),
			# Production of events, the exception of item 12.
			("121301", "Provider Establishment"),
			("170501", "Customer Establishment"),
			("200101", "Place of Service"),
			("200102", "Provider Establishment"),
			("990101", "No ISS"),
		):
			with self.subTest(code=code):
				self.assertEqual(services[code]["iss_location"], location)

	def test_nbs(self):
		snapshot = read_nbs()
		self.assertEqual((snapshot["nbs_version"], len(snapshot["codes"])), ("2.0", NBS))
		items = {service["service_item"] for service in read_services()["services"]}
		related = {item for code in snapshot["codes"] for item in code["service_items"]}
		self.assertEqual(items - related, {"99.01"})
		self.assertFalse(related - items)

	def test_formats(self):
		self.assertEqual(format_service(SOFTWARE), "01.01.01")
		self.assertEqual(format_nbs(SOFTWARE_NBS), "1.1502.10.00")


class TestServices(IntegrationTestCase):
	def setUp(self):
		# A site without the setup wizard has no Item Group and no UOM.
		self.item_group = self.record("Item Group", item_group_name="Brazil Test Services", is_group=1)
		self.uom = self.record("UOM", uom_name="Brazil Test Unit")

	def record(self, doctype, **values):
		"""Name of an existing record, or of a new one when the site has none."""
		return (
			frappe.db.get_value(doctype, {})
			or frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True).name
		)

	def item(self, **values):
		return frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": f"Brazil Test Service {frappe.generate_hash(length=8)}",
				"item_group": self.item_group,
				"stock_uom": self.uom,
				"is_stock_item": 0,
				**values,
			}
		)

	def search(self, txt="", item=None, page_len=20):
		return [
			row[0]
			for row in search_nbs("BR NBS", txt, "name", 0, page_len, {"service_item": item} if item else {})
		]

	def test_tables_are_loaded_idempotently(self):
		frappe.db.delete("BR NBS", {"name": SOFTWARE_NBS})
		frappe.db.set_value("BR National Service", SOFTWARE, "iss_location", "No ISS")
		result = sync_services()
		self.assertEqual(
			result["BR National Service"],
			{"inserted": 0, "updated": 1, "deleted": 0, "unchanged": SERVICES - 1},
		)
		self.assertEqual(result["BR NBS"], {"inserted": 1, "updated": 0, "deleted": 0, "unchanged": NBS - 1})
		for counts in sync_services().values():
			self.assertEqual((counts["inserted"], counts["updated"], counts["deleted"]), (0, 0, 0))
		self.assertEqual(
			frappe.db.get_value("BR National Service", SOFTWARE, "title"),
			"01.01.01 - Análise e desenvolvimento de sistemas.",
		)

	def test_service_item_follows_the_national_code(self):
		item = self.item(br_national_service=SOFTWARE, br_nbs=SOFTWARE_NBS, br_service_code="17.19").insert()
		self.assertEqual(item.br_service_code, "01.01")
		item.br_national_service = "171901"
		item.save()
		self.assertEqual(item.br_service_code, "17.19")
		item.br_national_service = None
		item.save()
		self.assertFalse(item.reload().br_service_code)

	def test_typed_service_item_is_kept_without_a_national_code(self):
		item = self.item(br_service_code="1.01").insert()
		item.save()
		self.assertEqual(item.br_service_code, "1.01")

	def test_codes_are_optional_and_must_exist(self):
		self.assertTrue(self.item().insert().name)
		for values in ({"br_national_service": "010199"}, {"br_nbs": "199999999"}):
			with self.subTest(values=values), self.assertRaises(frappe.LinkValidationError):
				self.item(**values).insert()

	def test_related_nbs_come_first(self):
		related = {code["code"] for code in read_nbs()["codes"] if "17.19" in code["service_items"]}
		found = self.search(item="17.19")
		self.assertEqual(set(found[: len(related)]), related)
		self.assertGreater(len(found), len(related))
		self.assertEqual(self.search()[0], "101011100")

	def test_nbs_search(self):
		self.assertEqual(self.search("1.1502.10"), [SOFTWARE_NBS])
		self.assertEqual(self.search("11502100"), [SOFTWARE_NBS])
		# Without accents, and not related to the item.
		self.assertIn("113022100", self.search("contabil", item="01.01"))
		self.assertEqual(self.search("%' OR 1=1"), [])
