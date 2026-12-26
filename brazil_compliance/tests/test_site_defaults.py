import frappe
from frappe.contacts.doctype.address_template.address_template import get_default_address_template
from frappe.tests import IntegrationTestCase
from frappe.utils import round_based_on_smallest_currency_fraction

from brazil_compliance.company_setup import PURCHASE_TEMPLATE, SALES_TEMPLATE
from brazil_compliance.site_defaults import set_site_defaults, unset_default_tax_templates


class TestSiteDefaults(IntegrationTestCase):
	def tearDown(self):
		frappe.db.rollback()
		frappe.clear_cache()

	def set_fraction(self, value):
		currency = frappe.get_doc("Currency", "BRL")
		currency.smallest_currency_fraction_value = value
		currency.save()
		set_site_defaults()

	def set_template(self, value):
		template = frappe.get_doc("Address Template", "Brazil")
		template.template = value
		template.save()
		set_site_defaults()
		return frappe.db.get_value("Address Template", "Brazil", "template")

	def test_install_sets_the_smallest_fraction(self):
		self.assertEqual(frappe.db.get_value("Currency", "BRL", "smallest_currency_fraction_value"), 0.01)

	def test_totals_in_reais_keep_the_cents(self):
		self.set_fraction(0)
		for total in (965.70, 0.01, 1234.56, 999999.99, -965.70):
			self.assertEqual(round_based_on_smallest_currency_fraction(total, "BRL"), total)

	def test_fraction_chosen_by_the_site_is_kept(self):
		self.set_fraction(0.05)
		self.assertEqual(frappe.db.get_value("Currency", "BRL", "smallest_currency_fraction_value"), 0.05)

	def test_generic_address_template_is_replaced(self):
		self.assertIn("br_neighborhood", self.set_template(get_default_address_template()))

	def test_address_template_changed_by_the_site_is_kept(self):
		self.assertEqual(self.set_template("{{ city }}"), "{{ city }}")

	def test_install_unsets_the_templates_of_companies_without_entries(self):
		def insert(doctype, name, **values):
			frappe.get_doc({"doctype": doctype, "name": name, **values}).db_insert()
			return name

		expected = {}
		for abbr, country, title, default in (
			("NEW", "Brazil", "Brazil ICMS 19%", 0),
			("USED", "Brazil", "Brazil ICMS 19%", 1),
			# Chosen by the site.
			("OWN", "Brazil", "ISS a Recolher", 1),
			("US", "United States", "US ST 6%", 1),
		):
			company = insert("Company", f"Defaults {abbr}", abbr=abbr, country=country)
			for doctype in (SALES_TEMPLATE, PURCHASE_TEMPLATE):
				name = insert(doctype, f"{title} - {abbr}", title=title, company=company, is_default=1)
				expected[doctype, name] = default
		insert("GL Entry", "defaults-test-entry", company="Defaults USED")
		unset_default_tax_templates()
		for (doctype, name), default in expected.items():
			with self.subTest(doctype=doctype, name=name):
				self.assertEqual(frappe.db.get_value(doctype, name, "is_default"), default)
