import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.ci_plan import ALL, GROUPS, RELEASE_BRANCH, check_results, groups_for, make_plan

REPOSITORY = "owner/brazil-compliance"


class TestGroups(TestCase):
	def test_paths(self):
		cases = {
			"docs/roadmap.md": {"docs"},
			"CONTRIBUTING.md": {"docs"},
			"README.md": {"docs", "package"},
			"brazil_compliance/validators/address.py": {"linters", "package", "server"},
			"brazil_compliance/manifests/company.json": {"linters", "package", "server"},
			"tests/test_scripts.py": {"linters", "scripts"},
			"tests/docs/test_links.py": {"linters", "docs"},
			"scripts/release_notes.py": {"linters", "scripts"},
			"scripts/check_package.py": {"linters", "scripts", "package"},
			"requirements/server.txt": {"server"},
			".github/ISSUE_TEMPLATE/bug_report.yml": {"linters"},
			".github/workflows/ci.yml": ALL,
			"scripts/ci_plan.py": ALL,
			"unknown.cfg": ALL,
		}
		for path, expected in cases.items():
			self.assertEqual(groups_for(path), set(expected), path)


class Repository:
	def __init__(self, directory):
		self.directory = directory
		self.git("init", "-q", "-b", "main")
		self.git("config", "user.email", "ci@example.invalid")
		self.git("config", "user.name", "CI")

	def git(self, *args):
		return subprocess.check_output(["git", *args], cwd=self.directory, text=True).strip()

	def commit(self, files):
		for path, content in files.items():
			target = Path(self.directory, path)
			target.parent.mkdir(parents=True, exist_ok=True)
			target.write_text(content)
		self.git("add", "-A")
		self.git("commit", "-q", "-m", "change")
		return self.git("rev-parse", "HEAD")


class TestPlan(TestCase):
	def setUp(self):
		self.repo = Repository(self.enterContext(TemporaryDirectory()))
		self.base = self.repo.commit(
			{
				"brazil_compliance/__init__.py": '__version__ = "0.1.0"\n',
				".release-please-manifest.json": '{".": "0.1.0"}\n',
				"CHANGELOG.md": "# Changelog\n",
				"docs/index.md": "# Index\n",
			}
		)

	def plan(self, event="push", base=None, **kwargs):
		return make_plan(event, base or self.base, cwd=self.repo.directory, **kwargs)

	def runs(self, plan):
		return {group for group, decision in plan["groups"].items() if decision["run"]}

	def test_docs_change_runs_only_docs(self):
		self.repo.commit({"docs/index.md": "# Changed\n"})
		self.assertEqual(self.runs(self.plan()), {"docs"})

	def test_code_change(self):
		self.repo.commit({"brazil_compliance/hooks.py": "app_name = 'x'\n"})
		self.assertEqual(self.runs(self.plan()), {"linters", "package", "server"})

	def test_pull_request_compares_with_merge_base(self):
		self.repo.git("checkout", "-q", "-b", "feature")
		self.repo.commit({"docs/index.md": "# Feature\n"})
		self.repo.git("checkout", "-q", "main")
		main_tip = self.repo.commit({"brazil_compliance/hooks.py": "app_name = 'x'\n"})
		self.repo.git("checkout", "-q", "feature")
		# The code change on main is not part of the pull request.
		self.assertEqual(self.runs(self.plan("pull_request", main_tip)), {"docs"})

	def test_full_runs(self):
		self.repo.commit({"docs/index.md": "# Changed\n"})
		for plan in (
			self.plan("schedule"),
			self.plan("workflow_dispatch"),
			make_plan("push", "0" * 40, cwd=self.repo.directory),
			make_plan("push", "f" * 40, cwd=self.repo.directory),
		):
			self.assertEqual(self.runs(plan), set(GROUPS))

	def release(self, files, head_ref=RELEASE_BRANCH, head_repository=REPOSITORY):
		self.repo.git("checkout", "-q", "-b", head_ref)
		self.repo.commit(files)
		return self.plan(
			"pull_request", head_ref=head_ref, head_repository=head_repository, repository=REPOSITORY
		)

	def test_release_pull_request_runs_nothing(self):
		plan = self.release(
			{
				"brazil_compliance/__init__.py": '__version__ = "0.2.0"\n',
				".release-please-manifest.json": '{".": "0.2.0"}\n',
				"CHANGELOG.md": "# Changelog\n\n## 0.2.0\n",
			}
		)
		self.assertEqual(self.runs(plan), set())

	def test_release_branch_with_code_runs_normally(self):
		plan = self.release({"brazil_compliance/__init__.py": '__version__ = "0.2.0"\nimport os\n'})
		self.assertEqual(self.runs(plan), {"linters", "package", "server"})

	def test_release_files_from_another_branch_run_normally(self):
		files = {"brazil_compliance/__init__.py": '__version__ = "0.2.0"\n'}
		self.assertEqual(self.runs(self.release(files, head_ref="feat/x")), {"linters", "package", "server"})

	def test_release_files_from_a_fork_run_normally(self):
		files = {"brazil_compliance/__init__.py": '__version__ = "0.2.0"\n'}
		plan = self.release(files, head_repository="someone/brazil-compliance")
		self.assertEqual(self.runs(plan), {"linters", "package", "server"})


class TestCheckResults(TestCase):
	def test_planned_jobs_succeed_and_others_are_skipped(self):
		outputs = {"linters": "true", "server": "false"}
		self.assertEqual(
			check_results(outputs, {"changes": "success", "linters": "success", "server": "skipped"}), []
		)

	def test_failures(self):
		outputs = {"linters": "true", "server": "false"}
		self.assertEqual(
			check_results(outputs, {"changes": "success", "linters": "skipped", "server": "failure"}),
			["linters: skipped, expected success", "server: failure, expected skipped"],
		)
		self.assertEqual(
			check_results({}, {"changes": "failure", "linters": "skipped"}), ["validation plan: failure"]
		)
