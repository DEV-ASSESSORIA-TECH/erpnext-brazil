"""Tests for the repository scripts. They need neither Frappe nor a site: `python -m unittest discover -s tests`."""

import importlib.util
import subprocess
import sys
import tomllib
from email.message import Message
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts import check_package
from scripts.check_test_results import check as check_test_results

ROOT = Path(__file__).resolve().parents[1]


class TestCheckTestResults(TestCase):
	def test_missing_empty_failed_and_all_skipped_reports_fail(self):
		with TemporaryDirectory() as directory:
			path = Path(directory) / "results.xml"
			with self.assertRaises(FileNotFoundError):
				check_test_results(path)
			for text in (
				"<testsuites/>",
				'<testsuite tests="1"><testcase><error>native error</error></testcase></testsuite>',
				"<testsuite><testcase><failure/></testcase></testsuite>",
				'<testsuite failures="1"><testcase/></testsuite>',
				"<testsuite><testcase><skipped/></testcase></testsuite>",
			):
				path.write_text(text)
				with self.subTest(text=text), self.assertRaises(ValueError):
					check_test_results(path)

	def test_concatenated_unit_and_integration_reports(self):
		with TemporaryDirectory() as directory:
			path = Path(directory) / "results.xml"
			ok = '<?xml version="1.0"?><testsuites><testsuite><testcase/></testsuite></testsuites>'
			path.write_text(ok + ok)
			check_test_results(path)
			path.write_text(
				ok + '<?xml version="1.0"?><testsuite><testcase><failure/></testcase></testsuite>'
			)
			with self.assertRaises(ValueError):
				check_test_results(path)


class TestCheckPackage(TestCase):
	def project(self):
		return tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]

	def metadata(self, **changes):
		project = self.project()
		values = {
			"Name": "brazil_compliance",
			"Version": "1.2.3",
			"License-Expression": project["license"],
			"Requires-Dist": list(project["dependencies"]),
			**changes,
		}
		metadata = Message()
		for key, value in values.items():
			for item in value if isinstance(value, list) else [value]:
				metadata[key] = item
		return metadata

	def test_metadata(self):
		project = self.project()
		check_package.check_metadata(self.metadata(), "1.2.3", project)
		for changes in (
			{"Version": "1.2.4"},
			{"License-Expression": "MIT"},
			{"Requires-Dist": []},
			{"Requires-Dist": ["frappe_provisioning>=0.5"]},
		):
			with self.subTest(changes=changes), self.assertRaises(ValueError):
				check_package.check_metadata(self.metadata(**changes), "1.2.3", project)

	def test_required_files_include_every_manifest(self):
		required = check_package.required_files(ROOT)
		for manifest in (ROOT / "brazil_compliance/manifests").glob("*.json"):
			self.assertIn(f"brazil_compliance/manifests/{manifest.name}", required)
		self.assertIn("brazil_compliance/locale/pt_BR.po", required)
		self.assertIn("brazil_compliance/data/ibge_municipalities.json", required)
		self.assertIn("brazil_compliance/data/cnae_subclasses.json", required)
		self.assertIn("brazil_compliance/data/national_services.json", required)
		self.assertIn("brazil_compliance/data/nbs.json", required)
		self.assertIn("brazil_compliance/public/js/address.js", required)
		self.assertIn("brazil_compliance/brazil/doctype/br_municipality/br_municipality.json", required)
		self.assertIn("brazil_compliance/brazil/sidebar/brazil/brazil.json", required)
		self.assertIn("brazil_compliance/dock/brazil_compliance/brazil_compliance.json", required)
		self.assertIn("brazil_compliance/patches/v0_10/__init__.py", required)
		self.assertIn("brazil_compliance/patches/v0_10/name_taxpayer_indicators.py", required)
		self.assertIn("brazil_compliance/public/icons/icons.svg", required)

	def test_built_distributions(self):
		if importlib.util.find_spec("build") is None:
			self.skipTest("build is not installed")
		with TemporaryDirectory() as directory:
			subprocess.run(
				[sys.executable, "-m", "build", "--outdir", directory, str(ROOT)],
				check=True,
				capture_output=True,
			)
			check_package.check(Path(directory))
			version = check_package.source_version((ROOT / "brazil_compliance/__init__.py").read_text())
			check_package.check(Path(directory), tag=f"v{version}")
			with self.assertRaises(ValueError):
				check_package.check(Path(directory), tag="v0.0.0-wrong")
			for wheel in Path(directory).glob("*.whl"):
				wheel.unlink()
			with self.assertRaises(ValueError):
				check_package.check(Path(directory))


class TestCheckSite(TestCase):
	def serve(self, files):
		import functools
		import threading
		from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

		directory = Path(self.enterContext(TemporaryDirectory()))
		for name, content in files.items():
			(directory / name).parent.mkdir(parents=True, exist_ok=True)
			(directory / name).write_text(content)

		class Quiet(SimpleHTTPRequestHandler):
			def log_message(self, *args):
				pass

		server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=directory))
		threading.Thread(target=server.serve_forever, daemon=True).start()
		self.addCleanup(server.server_close)
		self.addCleanup(server.shutdown)
		return f"http://127.0.0.1:{server.server_port}/"

	def test_pages_and_assets_are_followed(self):
		from scripts.check_site import check_site

		base = self.serve(
			{
				"index.html": '<a href="guide/">Guia</a><link href="style.css"><a href="https://example.invalid/">x</a>',
				"guide/index.html": '<img src="../logo.svg">',
				"style.css": "body { background: url('logo.svg'); }",
				"logo.svg": "<svg/>",
			}
		)
		check_site(base)

	def test_missing_page_fails(self):
		import urllib.error

		from scripts.check_site import check_site

		base = self.serve({"index.html": '<a href="missing/">Missing</a>'})
		with self.assertRaises(urllib.error.HTTPError):
			check_site(base)
