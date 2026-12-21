"""Offline checks for a WordPress checkout and its installable release archives."""
import argparse
import collections
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
LOG = "CHANGELOG.md"
SKIP = {".github", ".wordpress-org", ".git", "docs", "tests", "test", "vendor",
        "node_modules", "dist", "coverage", "tools", "scripts", "__pycache__"}
RUNTIME = {".php", ".js", ".css", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".scss",
           ".html", ".twig", ".sql", ".po", ".mo", ".svg", ".vue", ".json", ".lock"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def header(text, name):
    hits = re.findall(r"^[ \t/*#]*" + re.escape(name) + r":[ \t]*([^\s]+)",
                      text[:8192], re.I | re.M)
    require(len(hits) == 1, f"Expected one {name} field")
    return hits[0]


def check_version(plugin, readme, key=None, source=None):
    header(plugin, "Plugin Name")
    version = header(plugin, "Version")
    require(re.fullmatch(r"\d+(?:\.\d+)+(?:[-+.]?[A-Za-z][\w.-]*)?", version),
            f"Invalid version {version}")
    require(header(readme, "Stable tag") == version, f"Stable tag must match {version}")
    if key:
        pattern = (r"""(?:define\s*\(\s*['"]""" + re.escape(key) + r"""['"]\s*,|"""
                   r"\bconst\s+" + re.escape(key) + r"""\s*=)\s*['"]([^'"]+)['"]""")
        found = re.findall(pattern, source if source is not None else plugin)
        require(found == [version], f"{key} must match {version}")
    return version


def is_runtime(path, spec):
    root = PurePosixPath(spec["entry"]).parent
    p = PurePosixPath(path)
    if not p.is_relative_to(root) and not any(
            p.is_relative_to(r) for r in spec.get("extra_roots", [])):
        return False
    if SKIP.intersection(p.parts) or p.parts[0] in spec.get("ignore_roots", []):
        return False
    if p.name in {"package.json", "package-lock.json", "tsconfig.json", "wordpress-package.json",
                  "skills-lock.json", "openapitools.json"} or p.name.endswith((".test.js", ".test.php")):
        return False
    return p.suffix.lower() in RUNTIME


def entries(text, version=None):
    """Keep earlier releases and boilerplate out of the Unreleased comparison."""
    active = False
    result = []
    for line in text.splitlines():
        if line.startswith("## "):
            label = line[3:].strip()
            active = (label.strip("[]").casefold() == "unreleased" if version is None else
                      bool(re.match(r"^\[?v?" + re.escape(version) + r"(?:\]|\s|$)", label)
                           and re.search(r"\b\d{4}-\d{2}-\d{2}\b", label)))
        elif active and re.match(r"^\s*[-*+]\s+\S", line):
            result.append(" ".join(line.split()[1:]))
    return collections.Counter(result)


def check_log(text, previous, version, path, release=False):
    require(re.search(r"^## (?:Unreleased|\[Unreleased\])[ \t]*$", text, re.M | re.I),
            f"{path} needs an Unreleased section")
    if release:
        require(entries(text, version), f"{path} needs a dated {version} release with notes")
    if previous is not None:
        added = entries(text) - entries(previous)
        released = entries(text, version) - entries(previous, version)
        require(added or released, f"Add a user-facing bullet to {path} under Unreleased "
                                  f"or a dated {version} heading for a release")


def read_archive(path, spec, version):
    """Inspect an archive in place. Never extract or execute its contents."""
    slug = spec["slug"]
    seen = set()
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            name = info.filename
            parts = name.rstrip("/").split("/")
            key = name.rstrip("/").casefold()
            require(parts[0] == slug and (len(parts) > 1 or info.is_dir())
                    and not set(parts).intersection({"", ".", ".."})
                    and "\\" not in name and ":" not in name and key not in seen
                    and not stat.S_ISLNK(info.external_attr >> 16),
                    f"Unsafe, duplicate or unexpected ZIP path {name!r}")
            seen.add(key)
            lower = {part.lower() for part in parts}
            require(not lower.intersection({".git", ".github", "node_modules", "wp-config.php",
                                            "auth.json", ".npmrc", ".ds_store", "__pycache__"})
                    and not any(p.startswith(".env") for p in lower)
                    and not key.endswith((".pem", ".key", ".sql", ".log", ".bak", ".zip"))
                    and not (len(parts) == 2 and parts[1].lower() in
                             {"agents.md", "master_prompt.md", "tests", "phpunit.xml"})
                    and ("vendor" in lower or not lower.intersection({"tests", "test"})),
                    f"Unexpected development or private file {name!r}")

        def get(relative):
            filename = slug + "/" + relative
            require(filename in archive.NameToInfo, f"Missing {filename}")
            return archive.read(filename).decode("utf-8-sig")

        actual = check_version(get(Path(spec["entry"]).name), get("readme.txt"),
                               spec.get("constant"), get(spec["constant_file"])
                               if "constant_file" in spec else None)
        require(actual == version, f"{path} has version {actual}, expected {version}")
        for required in spec.get("required", []):
            require(archive.getinfo(slug + "/" + required).file_size > 0, f"Empty {required}")
        require(archive.testzip() is None, f"ZIP integrity error in {path}")
    with path.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    sidecar = Path(str(path) + ".sha256")
    if sidecar.exists():
        require(sidecar.read_text().split()[:1] == [checksum], f"Wrong checksum for {path}")
    print(f"{checksum}  {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Base commit SHA for changelog checks")
    parser.add_argument("--tag", help="Expected release tag, vX.Y.Z or X.Y.Z")
    parser.add_argument("--lint", action="store_true", help="Lint plugin PHP with PHP CLI")
    parser.add_argument("--archives", action="store_true", help="Check all configured builds")
    parser.add_argument("--zip", type=Path, help="Check one installable archive")
    parser.add_argument("--slug", help="Select a configured distribution")
    args = parser.parse_args()
    specs = json.loads(Path(__file__).with_name("plugins.json").read_text(encoding="utf-8"))
    require(specs and (not args.slug or args.slug in [s["slug"] for s in specs]), "Unknown plugin")
    changed = []
    if args.base and args.base != "0" * 40:
        require(re.fullmatch(r"[a-fA-F0-9]{7,40}", args.base), "Provide a Git commit SHA")
        changed = git("diff", "--name-only", "--no-renames", "-z", args.base, "HEAD", "--").split("\0")
    if args.lint:
        files = [p for p in git("ls-files", "-z", "--", "*.php").split("\0")
                 if p and any(is_runtime(p, s) for s in specs)]
        require(files, "No plugin PHP found")
        for file in files:
            subprocess.run(["php", "-l", str(ROOT / file)], check=True, stdout=subprocess.DEVNULL)
        print(f"PHP syntax passed for {len(files)} files")
    versions = set()
    for spec in specs:
        entry = ROOT / spec["entry"]
        read = lambda path: path.read_text(encoding="utf-8-sig")
        constant = read(entry.parent / spec["constant_file"]) if "constant_file" in spec else None
        version = check_version(read(entry), read(entry.parent / "readme.txt"), spec.get("constant"), constant)
        print(f"{spec['entry']} {version}")
        versions.add(version)
        selected = args.slug is None or args.slug == spec["slug"]
        release = bool(args.tag and selected)
        if release:
            require(args.tag.removeprefix("v") == version, f"Tag {args.tag} does not match {version}")
        touched = any(is_runtime(p, spec) for p in changed if p)
        for log in [LOG, *spec.get("additional_logs", [])]:
            previous = git("show", args.base + ":" + log) if touched else None
            check_log(read(ROOT / log), previous, version, log, release)
        if selected and (args.archives or args.zip):
            if args.zip:
                require(args.slug or len(specs) == 1, "Select a distribution with --slug")
            read_archive(args.zip or ROOT / spec["archive"].replace("{version}", version), spec, version)
    if any(s.get("shared_version") for s in specs):
        require(len(versions) == 1, "Keep distribution versions in sync")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        sys.exit(f"Verification failed - {error}")
