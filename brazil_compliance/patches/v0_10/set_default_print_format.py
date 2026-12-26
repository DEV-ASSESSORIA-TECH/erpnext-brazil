"""Print sales invoices with the format of this app, unless the site chose another one."""

from brazil_compliance.printing import set_default_print_format


def execute():
	set_default_print_format()
