import frappe
from frappe.contacts.doctype.address_template.address_template import get_default_address_template
from frappe.tests import IntegrationTestCase
from frappe.utils import round_based_on_smallest_currency_fraction

from erpnext_brazil.site_defaults import set_site_defaults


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
