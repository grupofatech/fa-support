"""Collect license evidence from an existing Windows build; never approve distribution."""
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path
from inventory_dependencies import flutter
from verify_native_inventory import verify_status

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def notices(directory):
    return [{"name": p.name, "bytes": p.stat().st_size, "sha256": digest(p)}
            for p in sorted(directory.iterdir())
            if p.is_file() and re.match(r"^(LICEN[CS]E|COPYING|NOTICE|copyright)(\.|$)", p.name, re.I)]

def build(root, flutter_project, installed, payload, engine, ffmpeg_log):
    lock = {p["name"]: p for p in flutter(root/"flutter"/"pubspec.lock")}
    actual_lock = flutter_project/"pubspec.lock"
    if actual_lock.read_bytes().replace(b"\r\n", b"\n") != (root/"flutter"/"pubspec.lock").read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Flutter lockfile differs")
    packages, features = verify_status((installed/"vcpkg"/"status").read_text(encoding="utf-8"))
    native = [{"name": name, "version": version, "port_revision": port,
               "notices": notices(installed/"x64-windows-static"/"share"/name)}
              for name, (version, port) in sorted(packages.items())]
    deps = json.loads((flutter_project/".flutter-plugins-dependencies").read_text(encoding="utf-8"))
    plugins = []
    seen = set()
    for item in deps["plugins"]["windows"]:
        name = item["name"]
        if name in seen or not re.fullmatch(r"[a-z0-9_]+", name):
            raise ValueError("Invalid plugin name")
        seen.add(name)
        folder = Path(item["path"])
        version = re.search(r"(?m)^version:\s*([^\r\n]+)", (folder/"pubspec.yaml").read_text(encoding="utf-8"))
        if not version or version.group(1).strip(" \"'") != lock[name]["version"]:
            raise ValueError("Plugin version mismatch: "+name)
        dll = payload/(name+"_plugin.dll")
        plugins.append({"name": name, "version": lock[name]["version"], "source": lock[name]["source"],
                        "resolved_ref": lock[name].get("resolved-ref"), "notices": notices(folder),
                        "payload_dll": dll.name if dll.is_file() else None,
                        "payload_dll_sha256": digest(dll) if dll.is_file() else None})
    mapped = {p["payload_dll"] for p in plugins if p["payload_dll"]}
    actual = {p.name for p in payload.glob("*_plugin.dll")}
    if mapped != actual:
        raise ValueError("Unmapped plugin DLL: "+repr(actual-mapped))
    notices_path = payload/"data"/"flutter_assets"/"NOTICES.Z"
    with gzip.open(notices_path, "rb") as stream:
        notice_text = stream.read(32*1024*1024+1)
    if len(notice_text)>32*1024*1024:
        raise ValueError("Notice archive exceeds bound")
    notice_text.decode("utf-8")
    engine_dll = payload/"flutter_windows.dll"
    engine_match = digest(engine_dll) == digest(engine/"flutter_windows.dll")
    if not engine_match:
        raise ValueError("Flutter engine mismatch")
    license_lines = sorted(set(re.findall(r"(?m)^License: ([^\r\n]+)", ffmpeg_log.read_text(encoding="utf-8", errors="replace"))))
    unresolved = [p["name"] for p in native+plugins if not p["notices"]]
    engine_notices = notices(engine)
    if not engine_notices:
        unresolved.append("Flutter engine")
    return {"schema":"fa-support-license-evidence-v1",
            "scope":"existing laboratory inputs and payload; not a binary SBOM or license clearance",
            "native":native, "ffmpeg_features":sorted(features), "ffmpeg_build_license":license_lines,
            "windows_plugins":plugins, "engine":{"dll_sha256":digest(engine_dll),"matches_sdk":engine_match,"notices":engine_notices},
            "flutter_notices":{"sha256":digest(notices_path),"decoded_sha256":hashlib.sha256(notice_text).hexdigest(),"decoded_bytes":len(notice_text)},
            "summary":{"native_packages":len(native),"native_with_notices":sum(bool(x["notices"]) for x in native),
                       "windows_plugins":len(plugins),"plugins_with_notices":sum(bool(x["notices"]) for x in plugins),
                       "mapped_plugin_dlls":len(mapped),"unresolved_notice_locations":unresolved},
            "license_clearance":False,"distribution_admission":False}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("root","flutter-project","installed","payload","engine","ffmpeg-log","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():
        raise ValueError("Output must not exist")
    result=build(a.root,a.flutter_project,a.installed,a.payload,a.engine,a.ffmpeg_log)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2)
        stream.write("\n")
    print(json.dumps({"summary":result["summary"],"ffmpeg_build_license":result["ffmpeg_build_license"],"license_clearance":False,"distribution_admission":False},indent=2))
