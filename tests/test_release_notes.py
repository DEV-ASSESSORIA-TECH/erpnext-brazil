from unittest import TestCase

from scripts.release_notes import CHANGELOG, ROOT, get_notes, get_section

SAMPLE = """# Changelog

## 0.3.0 - em preparação

Texto.

## 0.2.0 - 22/12/2026

Resumo com [link](lookups.md#provedores), [início](index.md) e [externo](https://exemplo.com.br/a.md).

### ✨ Novidades

- Item.

## 0.1.0 - 17/12/2026
"""


class TestReleaseNotes(TestCase):
	def test_section_ends_at_the_next_version(self):
		section = get_section(SAMPLE, "0.2.0")
		self.assertTrue(section.startswith("Resumo"))
		self.assertTrue(section.endswith("- Item."))

	def test_missing_undated_and_empty_sections_fail(self):
		for version, message in (
			("0.4.0", "no section"),
			("0.2", "no section"),
			("0.3.0", "date"),
			("0.1.0", "empty"),
		):
			with self.subTest(version=version), self.assertRaisesRegex(ValueError, message):
				get_section(SAMPLE, version)

	def test_notes_link_to_the_site_and_the_commits(self):
		notes = get_notes(SAMPLE, "v0.2.0")
		site = "https://dev-assessoria-tech.github.io/erpnext-brazil/"
		self.assertIn(f"[link]({site}lookups/#provedores)", notes)
		self.assertIn(f"[início]({site})", notes)
		self.assertIn("[externo](https://exemplo.com.br/a.md)", notes)
		self.assertIn("/blob/v0.2.0/CHANGELOG.md)", notes)

	def test_published_versions_have_notes(self):
		changelog = (ROOT / CHANGELOG).read_text(encoding="utf-8")
		for version in ("0.1.0", "0.2.0", "0.3.0", "0.4.0", "0.5.0"):
			get_section(changelog, version)
