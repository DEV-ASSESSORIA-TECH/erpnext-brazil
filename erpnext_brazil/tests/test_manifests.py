import frappe
from frappe.tests import IntegrationTestCase
from frappe_provisioning import engine

FIELDS = {
	"Company": ["br_municipal_registration", "br_crt", "br_tax_regime", "br_ibge_municipality_code"],
	"Address": ["br_address_number", "br_neighborhood", "br_ibge_municipality_code"],
	"Item": ["br_section", "br_service_code", "br_municipal_tax_code"],
}


class TestManifests(IntegrationTestCase):
	def test_fields_exist_after_install(self):
		for doctype, fieldnames in FIELDS.items():
			meta = frappe.get_meta(doctype)
			for fieldname in fieldnames:
				self.assertTrue(meta.has_field(fieldname), f"{doctype}.{fieldname}")

	def test_manifests_match_the_site(self):
		plan = engine.plan()
		self.assertEqual(plan.writes, [])
		self.assertEqual(plan.violations, [])
