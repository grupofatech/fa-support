"""Source dependency inventory; not a binary SBOM or license clearance."""
import argparse
import hashlib
import json
import re
import subprocess
import tomllib
from pathlib import Path

LOCKS = ("Cargo.lock", "libs/portable/Cargo.lock", "libs/virtual_display/Cargo.lock")

def cargo(root, cache=None):
    rows = {}
    for lock in LOCKS:
        for p in tomllib.loads((root / lock).read_text(encoding="utf-8"))["package"]:
            key = (p["name"], p["version"], p.get("source", "workspace"))
            row = rows.setdefault(key, dict(name=key[0], version=key[1], source=key[2],
                checksum=p.get("checksum"), manifests=[], license=None))
            if row["checksum"] != p.get("checksum"):
                raise ValueError("Conflicting Cargo checksums")
            row["manifests"].append(lock)
            if cache and key[2].startswith("registry+") and re.fullmatch(r"[A-Za-z0-9_-]+", key[0]) and re.fullmatch(r"[A-Za-z0-9.+_-]+", key[1]):
                for folder in sorted(cache.glob("index.crates.io-*")):
                    manifest = folder / (key[0] + "-" + key[1]) / "Cargo.toml"
                    if manifest.is_file():
                        metadata = tomllib.loads(manifest.read_text(encoding="utf-8"))["package"]
                        if metadata["name"] == key[0] and metadata["version"] == key[1]:
                            row["license"] = metadata.get("license")
                            break
    return [rows[k] for k in sorted(rows)]

def lockfile_scope(root, rows):
    """Distinguish workspace build pins from retained nested lock snapshots."""
    workspace = tomllib.loads((root / "Cargo.toml").read_text(encoding="utf-8")).get("workspace", {})
    members = set(workspace.get("members", []))
    for lock in LOCKS[1:]:
        if str(Path(lock).parent.as_posix()) not in members:
            raise ValueError("Nested lock workspace membership changed: " + lock)
    active = sum(LOCKS[0] in r["manifests"] for r in rows)
    return {
        "workspace_lock": LOCKS[0],
        "retained_nested_locks": list(LOCKS[1:]),
        "workspace_locked_entries": active,
        "retained_nested_only_entries": len(rows) - active,
    }


def flutter(path):
    # Parse the stable package-level subset of a generated pub lockfile.
    # Unrecognized structure fails rather than silently dropping package entries.
    rows = []
    current = None
    inside = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line == "packages:":
            inside = True
            continue
        if inside and line and not line.startswith((" ", "#")):
            break
        if not inside or not line.strip() or line.startswith("#"):
            continue
        m = re.fullmatch(r"  ([A-Za-z0-9_]+):", line)
        if m:
            current = {"name": m[1]}
            rows.append(current)
            continue
        if current is None:
            raise ValueError("Invalid package structure")
        m = re.fullmatch(r"    (dependency|source|version): (.+)", line)
        if m:
            current[m[1]] = m[2].strip('"\'')
        elif line.startswith("      "):
            m = re.fullmatch(r"      (sha256|resolved-ref): (.+)", line)
            if m:
                current[m[1]] = m[2].strip('"\'')
        elif not line.startswith("    description:"):
            raise ValueError("Unrecognized pub lock structure")
    if not rows or len({p["name"] for p in rows}) != len(rows):
        raise ValueError("Missing or duplicate Flutter packages")
    for p in rows:
        if not {"name", "dependency", "source", "version"} <= p.keys():
            raise ValueError("Incomplete Flutter package")
    return rows

def build(root, cache=None):
    v = json.loads((root/"vcpkg.json").read_text(encoding="utf-8"))
    paths = [*LOCKS, "flutter/pubspec.lock", "vcpkg.json", ".gitmodules", "libs/portable/requirements.txt"]
    hashes = {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
    links = subprocess.check_output(["git", "-C", str(root), "ls-files", "--stage"], text=True)
    submodules = [{"path": l.split("\t", 1)[1], "commit": l.split()[1]} for l in links.splitlines() if l.startswith("160000 ")]
    c = cargo(root, cache)
    f = flutter(root/"flutter/pubspec.lock")
    deps = v["dependencies"]
    return {"schema": "fa-support-source-inventory-v1", "scope": "all tracked lock snapshots including historical nested locks; not resolved Windows binary contents",
        "cargo_lockfile_scope": lockfile_scope(root, c),
        "revision": subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip(),
        "input_sha256": hashes, "cargo": c, "flutter": f,
        "vcpkg": {"dependencies": deps, "configuration": v.get("vcpkg-configuration"), "overrides": v.get("overrides")},
        "python_requirements": (root/"libs/portable/requirements.txt").read_text(encoding="utf-8").splitlines(),
        "submodules": submodules, "summary": {"cargo_unique":len(c), "cargo_license_from_local_metadata":sum(bool(x["license"]) for x in c),
        "flutter_packages":len(f), "vcpkg_declarations":len(deps), "vcpkg_unique_names":len({x if isinstance(x,str) else x["name"] for x in deps}),
        "submodules":len(submodules)}, "release_admission":False, "license_clearance":False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    p.add_argument("--cargo-cache", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    result = build(a.root, a.cargo_cache)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))

if __name__ == "__main__":
    main()
