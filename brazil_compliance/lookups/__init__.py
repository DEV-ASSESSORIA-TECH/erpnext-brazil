"""CEP and CNPJ lookups in public providers, always started by the user."""

from collections.abc import Callable

import frappe
import requests
from frappe import _
from frappe.utils import get_request_session, now_datetime

SETTINGS = "BR Lookup Settings"
TIMEOUT_SECONDS = 8
CACHE_SECONDS = 24 * 60 * 60


class LookupUnavailableError(frappe.ValidationError):
	"""No provider answered."""


class LookupNotFoundError(frappe.ValidationError):
	"""The providers answered and none has the record."""


def get_json(url: str) -> dict | None:
	"""The JSON object at `url`, None on HTTP 404. Other failures raise `requests.RequestException`."""
	response = get_request_session(max_retries=0).get(
		url, headers={"User-Agent": "brazil_compliance"}, timeout=TIMEOUT_SECONDS
	)
	if response.status_code == 404:
		return None
	response.raise_for_status()
	data = response.json()
	if not isinstance(data, dict):
		raise requests.exceptions.InvalidJSONError("the response is not a JSON object")
	return data


def is_enabled() -> bool:
	return bool(frappe.get_cached_doc(SETTINGS).enabled)


def set_bootinfo(bootinfo):
	"""`extend_bootinfo` hook: the forms show the lookup buttons only when lookups are enabled."""
	bootinfo.br_lookups_enabled = is_enabled()


def run_lookup(kind: str, key: str, providers: dict[str, Callable[[str], dict | None]]) -> dict:
	"""Query the providers chosen for `kind` in order and return the first record found.

	Each provider maps `key` to a normalized record, or None when it does not have it. The result
	is `{"values": record, "source": provider, "date": when it was fetched}`, cached for a day.
	"""
	settings = frappe.get_cached_doc(SETTINGS)
	if not settings.enabled:
		frappe.throw(_("Lookups are disabled in {0}").format(_(SETTINGS)), title=_("Lookup Disabled"))

	main = settings.get(f"{kind}_provider") or next(iter(providers))
	chosen = [name for name in (main, settings.get(f"{kind}_fallback")) if name]
	unavailable = False
	for name in chosen:
		# Change the version when the records change, so that an update does not read the old ones.
		cache_key = f"br_lookup:v2:{kind}:{name}:{key}"
		if cached := frappe.cache.get_value(cache_key):
			return cached
		try:
			values = providers[name](key)
		# The last four are answers with missing fields or unexpected types.
		except (requests.RequestException, AttributeError, KeyError, TypeError, ValueError) as error:
			unavailable = True
			# Deferred, so that the rollback of a failed request does not discard it.
			frappe.log_error(
				title=f"{kind.upper()} lookup failed: {name}",
				message=f"{type(error).__name__}: {error}",
				defer_insert=True,
			)
			continue
		if values:
			result = {"values": values, "source": name, "date": str(now_datetime().replace(microsecond=0))}
			frappe.cache.set_value(cache_key, result, expires_in_sec=CACHE_SECONDS)
			return result

	if unavailable:
		frappe.throw(
			_("The lookup services are unavailable. Fill in the fields manually or try again later."),
			LookupUnavailableError,
			title=_("Lookup Unavailable"),
		)
	frappe.throw(
		_("{0} was not found. Check the number or fill in the fields manually.").format(frappe.bold(key)),
		LookupNotFoundError,
		title=_("Not Found"),
	)
