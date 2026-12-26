"""Items that other apps add to the BR menu, with the `brazil_menu_items` hook.

They are stored in the native Sidebar of this app, so permissions, translations and the arrangement that
each user makes work as for any other item."""

import frappe
from frappe.modules.import_file import import_file_by_path

HOOK = "brazil_menu_items"


def sync_menu(app_name: str | None = None) -> None:
	"""Import the menu of this app again, with the items of the installed apps. Runs after a migration and
	after any app is installed or uninstalled."""
	path = frappe.get_app_path("brazil_compliance", "brazil", "sidebar", "brazil", "brazil.json")
	import_file_by_path(path, force=True, ignore_version=True, pre_process=add_items)


def sync_menu_after_uninstall(app_name: str | None = None) -> None:
	sync_menu(app_name)
	# Frappe commits before this hook, and not after.
	frappe.db.commit()


def add_items(sidebar) -> None:
	"""Put the sections of the other apps before the ones of this app. Sections with the same label are one."""
	sections = {}
	for section in frappe.get_hooks(HOOK):
		label = section["label"]
		header = {"type": "Section Break", "label": label, "icon": section.get("icon"), "indent": 1}
		_header, links = sections.setdefault(label, (header, []))
		links += [
			{"type": "Link", "link_type": "DocType", "child": 1, **link}
			for link in section.get("items") or []
		]
	rows = [row for header, links in sections.values() if links for row in (header, *links)]
	own_rows = [row.as_dict() for row in sidebar.items]
	sidebar.set("items", [])
	for idx, row in enumerate((*rows, *own_rows), start=1):
		sidebar.append("items", {"collapsible": 1, **row, "idx": idx})
