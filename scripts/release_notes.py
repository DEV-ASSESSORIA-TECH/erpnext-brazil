"""GitHub Release notes from the section of a version in docs/changelog.md.

`--check` verifies that the version in the release manifest has a section with text. It runs on every pull
request, so the release-please pull request cannot be merged without release notes.
`--date <tag> <DD/MM/YYYY>` replaces "em preparação" with the date in the heading of that version. The
release workflow runs it with the day of the merge.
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
SITE = "https://dev-assessoria-tech.github.io/brazil-compliance"
REPOSITORY = "https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance"

UNRELEASED = "em preparação"
HEADING = re.compile(r"^## (?P<version>\S+) - (?P<date>.+)$")
PAGE_LINK = re.compile(r"\]\((?P<page>[\w-]+)\.md(?P<anchor>#[^)]*)?\)")


def find_heading(lines: list[str], version: str) -> int:
	"""Index of the heading of `version`, dated or not."""
	for i, line in enumerate(lines):
		if (match := HEADING.match(line)) and match["version"] == version:
			return i
	raise ValueError(f"{CHANGELOG} has no section '## {version} - {UNRELEASED}'")


def set_date(changelog: str, version: str, date: str) -> str:
	"""The changelog with `date` in the heading of `version`. A heading that already has a date is kept."""
	datetime.strptime(date, "%d/%m/%Y")
	lines = changelog.splitlines(keepends=True)
	start = find_heading([line.rstrip("\n") for line in lines], version)
	lines[start] = lines[start].replace(f" - {UNRELEASED}", f" - {date}")
	return "".join(lines)


def get_section(changelog: str, version: str) -> str:
	"""Text of the section of `version`. Raises ValueError when it is missing or empty."""
	lines = changelog.splitlines()
	start = find_heading(lines, version)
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
	dating = len(sys.argv) == 4 and sys.argv[1] == "--date"
	if len(sys.argv) != 2 and not dating:
		print("usage: python -m scripts.release_notes --check | --date <tag> <date> | <tag>", file=sys.stderr)
		return 2
	changelog = (ROOT / CHANGELOG).read_text(encoding="utf-8")
	try:
		if dating:
			dated = set_date(changelog, sys.argv[2].removeprefix("v"), sys.argv[3])
			(ROOT / CHANGELOG).write_text(dated, encoding="utf-8")
		elif sys.argv[1] == "--check":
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
