"""The secondary CNAEs take one line in the form, without a section of their own."""

import frappe


def execute():
	for doctype in ("Company", "Customer", "Supplier"):
		frappe.delete_doc_if_exists("Custom Field", f"{doctype}-br_secondary_cnaes_section", force=True)
