"""Generate Windows installer identity from windows-release.h (metadata only)."""
import argparse
import json
import re
from pathlib import Path

def load_identity(header):
    names = ("VERSION_MAJOR", "VERSION_MINOR", "VERSION_PATCH", "VERSION_STRING", "COMPANY", "PRODUCT")
    values = {}
    for line in header.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r'#define FA_SUPPORT_([A-Z_]+) (.+)', line.strip())
        if match and match[1] in names:
            if match[1] in values:
                raise ValueError("Duplicate identity field: " + match[1])
            values[match[1]] = match[2]
    if set(values) != set(names):
        raise ValueError("Missing identity fields")
    parts = []
    for name, limit in zip(names[:3], (255, 255, 65535)):
        raw = values[name]
        if not re.fullmatch(r'0|[1-9][0-9]*', raw) or int(raw) > limit:
            raise ValueError("Invalid MSI version field: " + name)
        parts.append(raw)
    for name in names[3:]:
        raw = values[name]
        if not re.fullmatch(r'"[A-Za-z0-9 ._-]+"', raw):
            raise ValueError("Invalid identity string: " + name)
        values[name] = raw[1:-1]
    if values["VERSION_STRING"] != ".".join(parts):
        raise ValueError("Inconsistent version string")
    return {"ProductName": values["PRODUCT"], "Manufacturer": values["COMPANY"],
            "ProductVersion": values["VERSION_STRING"]}

def render_assembly(identity):
    product, company, version = (identity[k] for k in ("ProductName", "Manufacturer", "ProductVersion"))
    return ("// Generated from windows-release.h; do not edit.\n"
            "using System.Reflection;\n"
            f'[assembly: AssemblyTitle("{product} Installer")]\n'
            f'[assembly: AssemblyDescription("{product} Installer")]\n'
            f'[assembly: AssemblyCompany("{company}")]\n'
            f'[assembly: AssemblyProduct("{product}")]\n'
            f'[assembly: AssemblyVersion("{version}.0")]\n'
            f'[assembly: AssemblyFileVersion("{version}.0")]\n'
            f'[assembly: AssemblyInformationalVersion("{version}")]\n')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--header", type=Path, default=Path(__file__).with_name("windows-release.h"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    identity = load_identity(args.header)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "AssemblyInfo.generated.cs").write_text(render_assembly(identity), encoding="utf-8")
    (args.output / "msi-identity.json").write_text(json.dumps(identity, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
