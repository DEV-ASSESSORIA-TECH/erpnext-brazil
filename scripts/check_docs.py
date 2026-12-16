"""Check Markdown formatting and repository-local links and anchors."""

import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class References(HTMLParser):
	def __init__(self, html):
		super().__init__()
		self.links = []
		self.anchors = set()
		self.feed(html)

	def handle_starttag(self, tag, attributes):
		values = dict(attributes)
		if anchor := values.get("id"):
			self.anchors.add(anchor)
		for attribute in ("href", "src"):
			if link := values.get(attribute):
				self.links.append(link)


def github_slug(value, separator="-"):
	"""Heading anchor as GitHub renders root files: lowercase, accents kept, punctuation removed."""
	return re.sub(r"[^\w\- ]", "", value.strip().lower()).replace(" ", separator)


def validate(root):
	"""Check links and anchors. Pages under docs/ use the site's anchors (accents removed);
	root files such as README.md and CONTRIBUTING.md are read on GitHub and use GitHub's anchors."""
	import markdown

	root = root.resolve()
	docs = root / "docs"
	errors = []
	files = sorted([*root.glob("*.md"), *docs.rglob("*.md")])
	rendered = {}
	for path in files:
		content = path.read_text(encoding="utf-8")
		if any(line.startswith(("<<<<<<<", ">>>>>>>")) for line in content.splitlines()):
			errors.append(f"{path.relative_to(root)}: unresolved merge conflict")
		site_page = path.resolve().is_relative_to(docs)
		rendered[path.resolve()] = References(
			markdown.markdown(
				content,
				extensions=["pymdownx.superfences", "tables", "toc", "attr_list", "md_in_html"],
				extension_configs={} if site_page else {"toc": {"slugify": github_slug}},
			)
		)
	for path, references in rendered.items():
		for link in references.links:
			parsed = urlsplit(link)
			if parsed.scheme or parsed.netloc or parsed.path.startswith("/"):
				continue
			target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
			if target.is_dir():
				target /= "index.md"
			if not target.is_relative_to(root) or not target.is_file():
				errors.append(f"{path.relative_to(root)}: missing local target {link}")
			elif (
				parsed.fragment
				and target in rendered
				and unquote(parsed.fragment) not in rendered[target].anchors
			):
				errors.append(f"{path.relative_to(root)}: missing anchor {link}")
	if errors:
		raise ValueError("invalid documentation:\n" + "\n".join(errors))
	return [path for path in files if path.name != "CHANGELOG.md"]


def check(root):
	files = validate(root)
	subprocess.run([sys.executable, "-m", "mdformat", "--check", *(str(path) for path in files)], check=True)


if __name__ == "__main__":
	check(Path(__file__).resolve().parents[1])
