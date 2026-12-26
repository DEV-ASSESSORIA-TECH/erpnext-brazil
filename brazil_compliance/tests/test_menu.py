from unittest.mock import patch

import frappe
from frappe.boot import get_module_sidebars
from frappe.tests import IntegrationTestCase

from brazil_compliance import menu

SECTION = {
	"label": "Test Section",
	"icon": "file-text",
	"items": [
		{"label": "Test Link", "link_to": "ToDo", "icon": "receipt-text"},
		{"label": "Restricted Link", "link_to": "Server Script"},
	],
}


class TestMenu(IntegrationTestCase):
	def setUp(self):
		self.addCleanup(frappe.db.rollback)

	def sync(self, *sections):
		get_hooks = frappe.get_hooks

		def hooks(hook=None, *args, **kwargs):
			return list(sections) if hook == menu.HOOK else get_hooks(hook, *args, **kwargs)

		with patch.object(frappe, "get_hooks", hooks):
			menu.sync_menu("another_app")

	def labels(self):
		rows = frappe.get_all(
			"Sidebar Item", {"parent": "Brazil", "parenttype": "Sidebar"}, pluck="label", order_by="idx"
		)
		return rows

	def test_items_of_another_app(self):
		self.sync()
		own = self.labels()
		self.assertIn("BR Municipality", own)
		modified = frappe.db.get_value("Sidebar", "Brazil", "modified")
		self.sync(SECTION)
		self.assertEqual(self.labels(), ["Test Section", "Test Link", "Restricted Link", *own])
		# Repeated, it adds nothing, and the next version of the file is still newer.
		self.sync(SECTION)
		self.assertEqual(self.labels(), ["Test Section", "Test Link", "Restricted Link", *own])
		self.assertEqual(frappe.db.get_value("Sidebar", "Brazil", "modified"), modified)
		self.sync()
		self.assertEqual(self.labels(), own)

	def test_sections_with_the_same_label_are_one(self):
		other = {"label": "Test Section", "items": [{"label": "Other Link", "link_to": "Note"}]}
		self.sync(SECTION, other, {"label": "Empty Section", "items": []})
		self.assertEqual(
			self.labels()[:5],
			["Test Section", "Test Link", "Restricted Link", "Other Link", "Brazilian Tables"],
		)

	def test_user_sees_only_what_they_can_open(self):
		self.sync(SECTION)
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "menu@example.com",
				"first_name": "Menu",
				"send_welcome_email": 0,
				"roles": [{"role": "Accounts Manager"}],
			}
		).insert()
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(user.name)
		items = {item["label"]: item for item in get_module_sidebars()["Brazil"]["items"]}
		self.assertEqual(items["Test Link"]["link_to"], "ToDo")
		self.assertNotIn("Restricted Link", items)

	def test_hooks(self):
		self.assertIn("brazil_compliance.menu.sync_menu", frappe.get_hooks("after_migrate"))
		self.assertIn("brazil_compliance.menu.sync_menu", frappe.get_hooks("after_app_install"))
		self.assertIn(
			"brazil_compliance.menu.sync_menu_after_uninstall", frappe.get_hooks("after_app_uninstall")
		)
