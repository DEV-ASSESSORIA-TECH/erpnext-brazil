"""Apply this app's provisioning manifests.

frappe_provisioning is a Python dependency of this app (embedded mode). The same manifests also work
when frappe_provisioning is installed as the coordinating app: both read the `provisioning_manifests`
hook under the same owner, the execution lock serializes them, and a converged site has no writes.
"""

import click
import frappe
from frappe_provisioning.api import Provisioner, execution_lock
from frappe_provisioning.engine.report import format_plan
from frappe_provisioning.engine.resource import ProvisioningError

from brazil_compliance.cnae import sync_cnae
from brazil_compliance.municipalities import sync_municipalities
from brazil_compliance.services import sync_services
from brazil_compliance.simples_tables import sync_simples_tables

APP = "brazil_compliance"

# Seconds to wait for another provisioning run on the same site, such as `bench provisioning apply`.
LOCK_TIMEOUT = 60


def provisioner() -> Provisioner:
	"""Provisioner restricted to this app's manifests."""
	return Provisioner.from_apps(APP)


def plan():
	"""Print the differences between this app's manifests and the site. Writes nothing."""
	click.echo(format_plan(provisioner().plan()))


def apply():
	"""Apply this app's manifests and commit. `after_install` and `after_migrate` hook.

	Fails, after rolling back the open transaction, when the manifests have violations or the site
	does not converge. MariaDB DDL commits earlier writes, so a rollback does not undo schema changes.
	"""
	with execution_lock(timeout=LOCK_TIMEOUT):
		provisioner_ = provisioner()
		try:
			result = provisioner_.apply()
			if result.unstable:
				raise ProvisioningError(f"{APP}: provisioning did not converge")
			sync_municipalities()
			sync_cnae()
			sync_services()
			sync_simples_tables()
			frappe.db.commit()
		except BaseException:
			frappe.db.rollback()
			raise
	click.echo(format_plan(result))
	# Ownership state settles after the commit; a failure there leaves claims to adopt explicitly.
	if provisioner_.settlement_error is not None:
		raise ProvisioningError(f"{APP}: provisioning state was not settled after commit")
