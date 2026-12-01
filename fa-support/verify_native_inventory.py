"""Check the exact Windows native package plan and hash essential static libraries."""
import hashlib
import json
import re
import sys
from pathlib import Path

EXPECTED = {
    "amd-amf": ("1.4.35", 0), "aom": ("3.14.1", 0),
    "ffmpeg": ("7.1.1", 0), "ffnvcodec": ("12.1.14.0", 0),
    "libjpeg-turbo": ("3.2.0", 0), "libvpx": ("1.15.2", 0),
    "libyuv": ("1857", 0), "mfx-dispatch": ("1.35.1", 5),
    "opus": ("1.5.2", 0), "pkgconf": ("3.0.3", 0),
    "vcpkg-cmake": ("2024-04-23", 0), "vcpkg-cmake-config": ("2026-07-21", 0),
    "vcpkg-cmake-get-vars": ("2025-05-29", 0), "vcpkg-msbuild": ("2023-08-08", 0),
    "vcpkg-pkgconfig-get-modules": ("2024-04-03", 0), "vcpkg-tool-meson": ("1.9.0", 10),
}
FEATURES = {"amf", "nvcodec", "qsv"}
LIBRARIES = ("aom.lib", "vpx.lib", "avcodec.lib", "avformat.lib", "avutil.lib",
             "yuv.lib", "opus.lib", "libmfx.lib")

def verify_status(text):
    packages, features = {}, set()
    for block in re.split(r"\n\s*\n", text.strip()):
        fields = dict(line.split(": ", 1) for line in block.splitlines() if ": " in line and not line.startswith(" "))
        if fields.get("Status") != "install ok installed":
            continue
        if fields.get("Architecture") != "x64-windows-static":
            raise ValueError("Unexpected installed architecture")
        name = fields["Package"]
        if "Feature" in fields:
            if name == "ffmpeg":
                features.add(fields["Feature"])
            continue
        if name in packages:
            raise ValueError("Duplicate package: " + name)
        packages[name] = (fields["Version"], int(fields.get("Port-Version", "0")))
    if packages != EXPECTED:
        raise ValueError("Native plan mismatch: " + repr(packages))
    if not FEATURES <= features:
        raise ValueError("Missing FFmpeg features: " + repr(FEATURES - features))
    return packages, features

def verify(root):
    packages, features = verify_status((root/"vcpkg"/"status").read_text(encoding="utf-8"))
    libraries = {}
    for name in LIBRARIES:
        path = root/"x64-windows-static"/"lib"/name
        with path.open("rb") as handle:
            libraries[name] = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"status": "NATIVE_INVENTORY_PASS", "packages": packages,
            "ffmpeg_features": sorted(features), "sha256": libraries,
            "release_admission": False}

if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), indent=2))
