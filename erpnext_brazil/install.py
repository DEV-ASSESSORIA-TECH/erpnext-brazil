import click
from frappe_provisioning import engine
from frappe_provisioning.engine.report import format_plan


def after_install():
	"""Apply the provisioning manifests of installed apps, which include this app's custom fields."""
	result = engine.apply()
	click.echo(format_plan(result))
