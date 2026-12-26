"""Select the CI jobs affected by a change.

A pull request is compared with its merge base and a push with the last commit that passed CI on main.
Scheduled and manual runs, an unknown base and any file this script does not classify run every job.
A release-please pull request that only changes the version and the changelog runs none of them:
the push to main after its merge runs every affected job before the release is published.
"""

import json
import os
import re
import subprocess
import sys

GROUPS = ("linters", "scripts", "package", "docs", "server")
ALL = frozenset(GROUPS)

RELEASE_BRANCH = "release-please--branches--main"
RELEASE_MANIFEST = ".release-please-manifest.json"
VERSION_MODULE = "brazil_compliance/__init__.py"
RELEASE_FILES = frozenset({"CHANGELOG.md", RELEASE_MANIFEST, VERSION_MODULE})
VERSION_LINE = re.compile(r'__version__ = "[^"\\]+"')

# Exact paths, checked before the prefixes below.
FILES = {
	"README.md": {"docs", "package"},
	"LICENSE": {"package"},
	"pyproject.toml": {"linters", "package", "server"},
	"zensical.toml": {"docs"},
	"requirements/docs.txt": {"docs"},
	"requirements/ci.txt": {"linters", "scripts", "package"},
	"requirements/server.txt": {"server"},
	"scripts/check_docs.py": {"linters", "scripts", "docs"},
	"scripts/check_site.py": {"linters", "scripts", "docs"},
	"scripts/check_package.py": {"linters", "scripts", "package"},
	"scripts/check_test_results.py": {"linters", "scripts", "server"},
	"scripts/release_notes.py": {"linters", "scripts"},
	"scripts/ci_plan.py": ALL,
	".pre-commit-config.yaml": ALL,
	"release-please-config.json": {"linters"},
	RELEASE_MANIFEST: {"linters"},
	".gitignore": {"linters"},
	".editorconfig": {"linters"},
}

# Path prefixes, first match wins.
PREFIXES = (
	(".github/workflows/", ALL),
	(".github/", {"linters"}),
	("brazil_compliance/", {"linters", "package", "server"}),
	("docs/", {"docs"}),
	("tests/docs/", {"linters", "docs"}),
	("tests/", {"linters", "scripts"}),
)


def groups_for(path: str) -> set[str]:
	"""Jobs that a change to `path` can affect; every job when the path is not classified."""
	if path in FILES:
		return set(FILES[path])
	for prefix, groups in PREFIXES:
		if path.startswith(prefix):
			return set(groups)
	if "/" not in path and path.endswith(".md"):
		return {"docs"}
	return set(ALL)


def git(*args: str, cwd=None) -> str:
	return subprocess.check_output(["git", *args], cwd=cwd, text=True, stderr=subprocess.PIPE)


def show(ref: str, path: str, cwd=None) -> str | None:
	try:
		return git("show", f"{ref}:{path}", cwd=cwd)
	except subprocess.CalledProcessError:
		return None


def changed_files(base: str, head: str = "HEAD", cwd=None) -> list[str]:
	output = git("diff", "--name-only", "--no-renames", "-z", base, head, cwd=cwd)
	return [path for path in output.split("\0") if path]


def version_only(base: str, head: str, cwd=None) -> bool:
	"""The version module differs only in its `__version__` assignment."""
	old, new = show(base, VERSION_MODULE, cwd), show(head, VERSION_MODULE, cwd)
	if old is None or new is None:
		return False
	old_lines, new_lines = old.splitlines(), new.splitlines()
	return len(old_lines) == len(new_lines) and all(
		before == after or (VERSION_LINE.fullmatch(before) and VERSION_LINE.fullmatch(after))
		for before, after in zip(old_lines, new_lines, strict=True)
	)


def manifest_version_only(base: str, head: str, cwd=None) -> bool:
	"""The release manifest still holds only the root package version."""
	try:
		old, new = (json.loads(show(ref, RELEASE_MANIFEST, cwd) or "") for ref in (base, head))
	except ValueError:
		return False
	return (
		isinstance(old, dict)
		and isinstance(new, dict)
		and set(old) == set(new) == {"."}
		and isinstance(new["."], str)
		and bool(new["."])
	)


def release_only(base: str, changed: list[str], head: str = "HEAD", cwd=None) -> bool:
	"""Changelog, release manifest and version assignment, and nothing else."""
	if not changed or not set(changed) <= RELEASE_FILES:
		return False
	if VERSION_MODULE in changed and not version_only(base, head, cwd):
		return False
	return RELEASE_MANIFEST not in changed or manifest_version_only(base, head, cwd)


def make_plan(
	event: str,
	base: str | None = None,
	*,
	head_ref: str | None = None,
	head_repository: str | None = None,
	repository: str | None = None,
	cwd=None,
) -> dict:
	"""Decide, for each job group, whether it runs and why."""

	def everything(reason: str) -> dict:
		return {"changed": None, "groups": {group: {"run": True, "reason": reason} for group in GROUPS}}

	if event not in {"push", "pull_request"}:
		return everything(f"full run on {event}")
	if not base or set(base) == {"0"}:
		return everything("no comparison base")
	try:
		if event == "pull_request":
			base = git("merge-base", base, "HEAD", cwd=cwd).strip()
		changed = changed_files(base, cwd=cwd)
	except subprocess.CalledProcessError:
		# A base that is not in the history, after a force push for example.
		return everything("comparison base not available")

	if (
		event == "pull_request"
		and head_ref == RELEASE_BRANCH
		and repository
		and head_repository == repository
		and release_only(base, changed, cwd=cwd)
	):
		reason = "release metadata; validated on main after the merge"
		return {"changed": changed, "groups": {group: {"run": False, "reason": reason} for group in GROUPS}}

	affected = set().union(*(groups_for(path) for path in changed))
	return {
		"changed": changed,
		"groups": {
			group: {"run": group in affected, "reason": "changed" if group in affected else "unaffected"}
			for group in GROUPS
		},
	}


def emit(plan: dict) -> None:
	print(json.dumps(plan, indent=2))
	if output := os.environ.get("GITHUB_OUTPUT"):
		with open(output, "a") as stream:
			for group, decision in plan["groups"].items():
				stream.write(f"{group}={str(decision['run']).lower()}\n")
	if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
		with open(summary, "a") as stream:
			stream.write("## Validation plan\n\n| Job group | Runs | Reason |\n| --- | --- | --- |\n")
			for group, decision in plan["groups"].items():
				stream.write(f"| {group} | {'yes' if decision['run'] else 'no'} | {decision['reason']} |\n")
			if plan["changed"] is not None:
				stream.write(f"\n{len(plan['changed'])} changed files.\n")


def check_results(plan_outputs: dict, results: dict) -> list[str]:
	"""Problems in the job results, given the plan outputs: planned jobs succeed, the others are skipped."""
	problems = []
	if results.get("changes") != "success":
		return [f"validation plan: {results.get('changes')}"]
	for job, result in results.items():
		if job == "changes":
			continue
		planned = plan_outputs.get(job) == "true"
		expected = "success" if planned else "skipped"
		if result != expected:
			problems.append(f"{job}: {result}, expected {expected}")
	return problems


def main() -> int:
	if sys.argv[1:] == ["--check-results"]:
		needs = json.loads(os.environ["RESULTS"])
		outputs = needs.get("changes", {}).get("outputs", {})
		results = {job: value["result"] for job, value in needs.items()}
		print(json.dumps(results, indent=2))
		problems = check_results(outputs, results)
		for problem in problems:
			print(f"::error::{problem}")
		return 1 if problems else 0

	plan = make_plan(
		os.environ.get("GITHUB_EVENT_NAME", "push"),
		os.environ.get("BASE_SHA"),
		head_ref=os.environ.get("GITHUB_HEAD_REF"),
		head_repository=os.environ.get("HEAD_REPOSITORY"),
		repository=os.environ.get("GITHUB_REPOSITORY"),
	)
	emit(plan)
	return 0


if __name__ == "__main__":
	sys.exit(main())
