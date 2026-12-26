"""Verify the built wheel and sdist: version, license, dependencies and packaged Frappe resources."""

import argparse
import ast
import email
import tarfile
import tomllib
import zipfile
from email.message import Message
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "brazil_compliance"


def source_version(source: str) -> str:
	for node in ast.parse(source).body:
		if isinstance(node, ast.Assign) and any(
			isinstance(target, ast.Name) and target.id == "__version__" for target in node.targets
		):
			return ast.literal_eval(node.value)
	raise ValueError("missing __version__")


def required_files(root: Path) -> set[str]:
	"""Files a site needs from the package: hooks, modules, manifests, data, form scripts, navigation and translations."""
	package = root / PACKAGE
	fixed = {"__init__.py", "hooks.py", "modules.txt", "patches.txt", "provisioning.py", "locale/pt_BR.po"}
	manifests = {path.relative_to(package).as_posix() for path in (package / "manifests").glob("*.json")}
	if not manifests:
		raise ValueError("no manifests found in the source tree")
	resources = {
		path.relative_to(package).as_posix()
		for directory in (
			package / "data",
			package / "brazil",
			package / "dock",
			package / "patches",
			package / "public",
		)
		for path in directory.rglob("*")
		if path.is_file() and path.suffix in {".js", ".json", ".py", ".svg"}
	}
	return {f"{PACKAGE}/{name}" for name in fixed | manifests | resources}


def check_metadata(metadata: Message, version: str, project: dict):
	if metadata["Name"].replace("-", "_") != PACKAGE or metadata["Version"] != version:
		raise ValueError(f"unexpected metadata {metadata['Name']} {metadata['Version']}")
	if metadata["License-Expression"] != project["license"]:
		raise ValueError(f"license {metadata['License-Expression']!r} does not match {project['license']!r}")
	declared = sorted(metadata.get_all("Requires-Dist") or [])
	expected = sorted(dependency.replace(" ", "") for dependency in project["dependencies"])
	if [dependency.replace(" ", "") for dependency in declared] != expected:
		raise ValueError(f"dependencies {declared} do not match {expected}")


def check(directory: Path, tag: str | None = None, root: Path = ROOT):
	version = source_version((root / PACKAGE / "__init__.py").read_text())
	project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
	if tag and tag != f"v{version}":
		raise ValueError(f"tag {tag!r} does not match v{version}")
	required = required_files(root)

	wheels = list(directory.glob(f"{PACKAGE}-{version}-*.whl"))
	sdists = list(directory.glob(f"{PACKAGE}-{version}.tar.gz"))
	if len(wheels) != 1 or len(sdists) != 1:
		raise ValueError(f"expected one wheel and one sdist for {version} in {directory}")

	with zipfile.ZipFile(wheels[0]) as wheel:
		names = set(wheel.namelist())
		if missing := required - names:
			raise ValueError(f"wheel is missing {sorted(missing)}")
		metadata_name = next(name for name in names if name.endswith(".dist-info/METADATA"))
		check_metadata(email.message_from_bytes(wheel.read(metadata_name)), version, project)

	with tarfile.open(sdists[0]) as sdist:
		prefix = f"{PACKAGE}-{version}/"
		names = {name.removeprefix(prefix) for name in sdist.getnames()}
		if missing := (required | {"LICENSE", "pyproject.toml"}) - names:
			raise ValueError(f"sdist is missing {sorted(missing)}")
	print(f"Verified {wheels[0].name} and {sdists[0].name}")


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("directory", type=Path, nargs="?", default=ROOT / "dist")
	parser.add_argument("--tag")
	args = parser.parse_args()
	check(args.directory, tag=args.tag)
