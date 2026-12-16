from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.check_docs import validate


class TestDocumentationChecks(TestCase):
	def setUp(self):
		self.root = Path(self.enterContext(TemporaryDirectory()))
		(self.root / "docs").mkdir()
		(self.root / "docs/index.md").write_text("# Início\n\n## Rótulos em inglês\n")
		(self.root / "README.md").write_text("# Readme\n\n[Guia](docs/index.md#inicio)\n")

	def test_root_links_and_generated_changelog_are_validated(self):
		(self.root / "CHANGELOG.md").write_text("# Changelog\n")
		self.assertNotIn(self.root / "CHANGELOG.md", validate(self.root))
		(self.root / "CHANGELOG.md").write_text("[Broken](missing.md)\n")
		with self.assertRaisesRegex(ValueError, "missing local target"):
			validate(self.root)

	def test_missing_anchor_and_conflict_fail(self):
		readme = self.root / "README.md"
		for content, message in (
			("[Guia](docs/index.md#missing)", "missing anchor"),
			("<<<<<<< conflict", "merge conflict"),
		):
			readme.write_text(content)
			with self.subTest(content=content), self.assertRaisesRegex(ValueError, message):
				validate(self.root)

	def test_accented_headings_use_ascii_anchors(self):
		# The site generator drops accents from heading anchors; links must use the same form.
		(self.root / "README.md").write_text("[Guia](docs/index.md#rotulos-em-ingles)\n")
		validate(self.root)
		(self.root / "README.md").write_text("[Guia](docs/index.md#rótulos-em-inglês)\n")
		with self.assertRaisesRegex(ValueError, "missing anchor"):
			validate(self.root)

	def test_code_examples_are_not_treated_as_links(self):
		(self.root / "README.md").write_text("```python\n[example](not-a-file)\n```\n")
		validate(self.root)

	def test_links_inside_cards_and_details_are_checked(self):
		for tag in ("div", "details"):
			with self.subTest(tag=tag):
				(self.root / "docs/index.md").write_text(
					f"<{tag} markdown>\n\n[Broken](missing.md)\n\n</{tag}>\n"
				)
				with self.assertRaisesRegex(ValueError, "missing local target"):
					validate(self.root)

	def test_root_files_use_github_anchors(self):
		(self.root / "CONTRIBUTING.md").write_text("# Contribuindo\n\n## Verificações\n")
		(self.root / "README.md").write_text("[Verificações](CONTRIBUTING.md#verificações)\n")
		validate(self.root)
		(self.root / "README.md").write_text("[Verificações](CONTRIBUTING.md#verificacoes)\n")
		with self.assertRaisesRegex(ValueError, "missing anchor"):
			validate(self.root)
