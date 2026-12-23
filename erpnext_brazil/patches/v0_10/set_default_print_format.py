"""Print sales invoices with the format of this app, unless the site chose another one."""

from erpnext_brazil.printing import set_default_print_format


def execute():
	set_default_print_format()
