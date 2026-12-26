import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance.cnae import format_cnae, read_snapshot, sync_cnae

SOFTWARE = "6201501"
ACCOUNTING = "6920601"
TOTAL = 1332


def new_party(doctype, main=None, secondary=()):
	name = f"Brazil Test {doctype} {frappe.generate_hash(length=8)}"
	return frappe.get_doc(
		{
			"doctype": doctype,
			f"{doctype.lower()}_name": name,
			"br_main_cnae": main,
			"br_secondary_cnaes": [{"cnae": code} for code in secondary],
		}
	)


class TestCNAESnapshot(UnitTestCase):
	def test_snapshot_has_all_subclasses(self):
		snapshot = read_snapshot()
		self.assertEqual(snapshot["cnae_version"], "2.3")
		self.assertEqual(len(snapshot["subclasses"]), TOTAL)
		descriptions = {subclass["code"]: subclass["description"] for subclass in snapshot["subclasses"]}
		self.assertEqual(descriptions[ACCOUNTING], "ATIVIDADES DE CONTABILIDADE")

	def test_format(self):
		self.assertEqual(format_cnae(SOFTWARE), "6201-5/01")


class TestCNAE(IntegrationTestCase):
	def test_snapshot_is_loaded_idempotently(self):
		frappe.db.delete("BR CNAE", {"name": SOFTWARE})
		frappe.db.set_value("BR CNAE", ACCOUNTING, "description", "Changed")
		frappe.get_doc(
			{
				"doctype": "BR CNAE",
				"cnae_code": "0000000",
				"description": "Not in the snapshot",
				"cnae_version": "test",
				"snapshot_version": "test",
				"reference_date": "2026-12-22",
			}
		).insert(ignore_permissions=True)
		self.assertEqual(sync_cnae(), {"inserted": 1, "updated": 1, "deleted": 1, "unchanged": TOTAL - 2})
		self.assertEqual(sync_cnae(), {"inserted": 0, "updated": 0, "deleted": 0, "unchanged": TOTAL})
		self.assertEqual(
			frappe.db.get_value("BR CNAE", ACCOUNTING, "title"), "6920-6/01 - ATIVIDADES DE CONTABILIDADE"
		)

	def test_doctype_rejects_an_invalid_code(self):
		with self.assertRaisesRegex(frappe.ValidationError, "7 digits"):
			frappe.get_doc({"doctype": "BR CNAE", "cnae_code": "6201-5/01", "description": "Test"}).insert(
				ignore_permissions=True, ignore_mandatory=True
			)

	def test_party_stores_main_and_secondary(self):
		for doctype in ("Customer", "Supplier"):
			with self.subTest(doctype=doctype):
				name = new_party(doctype, SOFTWARE, [ACCOUNTING, "6202300"]).insert().name
				party = frappe.get_doc(doctype, name)
				self.assertEqual(party.br_main_cnae, SOFTWARE)
				self.assertEqual([row.cnae for row in party.br_secondary_cnaes], [ACCOUNTING, "6202300"])

	def test_cnaes_are_optional(self):
		for doctype in ("Customer", "Supplier"):
			self.assertTrue(new_party(doctype).insert().name)
			self.assertTrue(new_party(doctype, None, [ACCOUNTING]).insert().name)

	def test_unknown_code_is_rejected(self):
		for main, secondary in (("9999999", []), (SOFTWARE, ["9999999"])):
			with self.subTest(main=main), self.assertRaises(frappe.LinkValidationError):
				new_party("Customer", main, secondary).insert()

	def test_repeated_code_is_rejected(self):
		for doctype in ("Company", "Customer", "Supplier"):
			for secondary in ([SOFTWARE], [ACCOUNTING, ACCOUNTING]):
				with (
					self.subTest(doctype=doctype, secondary=secondary),
					self.assertRaisesRegex(frappe.ValidationError, "is repeated"),
				):
					new_party(doctype, SOFTWARE, secondary).run_method("validate")
