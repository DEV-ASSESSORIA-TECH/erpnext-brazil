"""GitHub Release notes from the section of a version in docs/changelog.md.

`--check` verifies that the version in the release manifest has a dated section. It runs on every pull
request, so the release-please pull request cannot be merged without release notes.
`<tag>` prints the notes of that version, with links that work outside the site.
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = "docs/changelog.md"
MANIFEST = ".release-please-manifest.json"
SITE = "https://dev-assessoria-tech.github.io/erpnext-brazil"
REPOSITORY = "https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil"

HEADING = re.compile(r"^## (?P<version>\S+) - (?P<date>.+)$")
PAGE_LINK = re.compile(r"\]\((?P<page>[\w-]+)\.md(?P<anchor>#[^)]*)?\)")


def get_section(changelog: str, version: str) -> str:
	"""Text under `## <version> - DD/MM/YYYY`. Raises ValueError when it is missing, undated or empty."""
	lines = changelog.splitlines()
	starts = [
		i for i, line in enumerate(lines) if (match := HEADING.match(line)) and match["version"] == version
	]
	if not starts:
		raise ValueError(f"{CHANGELOG} has no section '## {version} - DD/MM/YYYY'")
	start = starts[0]
	try:
		datetime.strptime(HEADING.match(lines[start])["date"], "%d/%m/%Y")
	except ValueError:
		raise ValueError(f"{CHANGELOG}: the section of {version} needs its date, DD/MM/YYYY") from None
	end = next((i for i, line in enumerate(lines) if i > start and line.startswith("## ")), len(lines))
	section = "\n".join(lines[start + 1 : end]).strip()
	if not section:
		raise ValueError(f"{CHANGELOG}: the section of {version} is empty")
	return section


def get_notes(changelog: str, tag: str) -> str:
	"""Release body: the section, with links to the site, and a link to the list of commits."""

	def site_link(match):
		page = "" if match["page"] == "index" else f"{match['page']}/"
		return f"]({SITE}/{page}{match['anchor'] or ''})"

	section = PAGE_LINK.sub(site_link, get_section(changelog, tag.removeprefix("v")))
	return f"{section}\n\n[Lista técnica de mudanças]({REPOSITORY}/blob/{tag}/CHANGELOG.md)\n"


def main() -> int:
	if len(sys.argv) != 2:
		print("usage: python -m scripts.release_notes --check | <tag>", file=sys.stderr)
		return 2
	changelog = (ROOT / CHANGELOG).read_text(encoding="utf-8")
	try:
		if sys.argv[1] == "--check":
			version = json.loads((ROOT / MANIFEST).read_text())["."]
			get_section(changelog, version)
			print(f"{CHANGELOG} describes {version}")
		else:
			print(get_notes(changelog, sys.argv[1]), end="")
	except ValueError as error:
		print(f"::error::{error}", file=sys.stderr)
		return 1
	return 0


if __name__ == "__main__":
	sys.exit(main())
