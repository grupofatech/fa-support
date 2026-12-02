"""Verify the exact experimental client payload; no release admission."""
import hashlib
import json
import re
import sys
from pathlib import Path
from generate_blocked_msi_fixture import check_regular, RESERVED

def validate(manifest, expected):
    if manifest.get("install_admission") is not False or manifest.get("distribution_admission") is not False:
        raise ValueError("Admission must be false")
    if not re.fullmatch(r"[a-f0-9]{40}", manifest.get("source_commit","")):
        raise ValueError("Invalid source commit")
    rows=manifest["files"]
    seen=set()
    for r in rows:
        rel=r["path"]
        if not isinstance(rel,str) or any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_. -]{0,79}",p) or p.endswith((".", " ")) or p.split(".")[0].upper() in RESERVED for p in rel.split("/")):
            raise ValueError("Unsafe payload path")
        if rel.lower() in seen:
            raise ValueError("Duplicate payload path")
        seen.add(rel.lower())
        if type(r["size"]) is not int or not 0<r["size"]<=128*1024*1024 or not re.fullmatch(r"[a-fA-F0-9]{64}",r["sha256"]):
            raise ValueError("Invalid size or hash")
    if {r["path"] for r in rows} != set(expected) or len(rows)!=len(expected):
        raise ValueError("Unexpected client inventory")
    if sum(r["size"] for r in rows)>256*1024*1024:
        raise ValueError("Payload too large")
    return sorted(rows,key=lambda r:r["path"].lower())

def stage(payload, rows, output):
    check_regular(payload,True)
    if output.exists() or output.resolve().is_relative_to(payload.resolve()):
        raise ValueError("Unsafe output")
    output.mkdir(parents=True)
    files=output/"files"; files.mkdir()
    plan=[]
    for i,r in enumerate(rows,1):
        source=payload
        parts=r["path"].split("/")
        for j,part in enumerate(parts):
            source=source/part
            check_regular(source,j<len(parts)-1)
        with source.open("rb") as f:
            data=f.read(r["size"]+1)
        if len(data)!=r["size"] or hashlib.sha256(data).hexdigest()!=r["sha256"].lower():
            raise ValueError("Digest mismatch: "+r["path"])
        name=f"F{i:04}"
        (files/name).write_bytes(data)
        plan.append(dict(r,cab_name=name))
    lines=[".OPTION EXPLICIT",".Set CabinetNameTemplate=FASupportClient.cab",".Set DiskDirectoryTemplate=.",".Set CompressionType=MSZIP",".Set Cabinet=on",".Set Compress=on",".Set MaxDiskSize=0"]+[f"files\\{r['cab_name']} {r['cab_name']}" for r in plan]
    (output/"payload.ddf").write_bytes(("\r\n".join(lines)+"\r\n").encode("ascii"))
    (output/"plan.json").write_text(json.dumps(plan,indent=2),encoding="utf-8")
    return plan

def bind_package_plan(manifest, plan, expected):
    """Bind the MSI file table and cabinet identifiers to the build manifest."""
    rows=validate(manifest,expected)
    if plan.get("source_commit")!=manifest["source_commit"]:
        raise ValueError("Package source commit mismatch")
    required=[{"path":r["path"],"size":r["size"],"sha256":r["sha256"].lower(),
               "cab_name":f"F{i:04}"} for i,r in enumerate(rows,1)]
    if plan.get("files")!=required:
        raise ValueError("Package plan does not match build manifest")
    return required

def verify_extracted(plan, folder):
    check_regular(folder,True)
    if not 1<=len(plan)<=200 or any(r.get("cab_name")!=f"F{i:04}" or type(r.get("size")) is not int or not 0<r["size"]<=128*1024*1024 or not re.fullmatch(r"[a-fA-F0-9]{64}",r.get("sha256","")) for i,r in enumerate(plan,1)):
        raise ValueError("Invalid cabinet plan")
    actual={p.name for p in folder.iterdir()}
    expected={r["cab_name"] for r in plan}
    if actual!=expected:
        raise ValueError(f"Cabinet inventory mismatch: missing={sorted(expected-actual)!r}, extra={sorted(actual-expected)!r}")
    for r in plan:
        p=folder/r["cab_name"]; check_regular(p)
        with p.open("rb") as f:
            data=f.read(r["size"]+1)
        if len(data)!=r["size"] or hashlib.sha256(data).hexdigest()!=r["sha256"].lower():
            raise ValueError("Cabinet digest mismatch")
    return len(plan)

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--payload",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--extracted",type=Path)
    a=p.parse_args()
    obj=json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    if a.extracted:
        n=verify_extracted(obj,a.extracted)
        status="CLIENT_CABINET_ROUNDTRIP_PASS_NOT_ADMITTED"
    else:
        expected=json.loads(Path(__file__).with_name("windows-client-paths.json").read_text(encoding="utf-8"))["paths"]
        rows=validate(obj,expected)
        n=len(rows)
        status="CLIENT_MANIFEST_BOUNDARY_PASS_NOT_ADMITTED"
        if a.payload and a.output:
            stage(a.payload,rows,a.output)
            status="CLIENT_CABINET_PLAN_NOT_ADMITTED"
        elif a.payload or a.output:
            p.error("Specify both --payload and --output")
    print(json.dumps({"status":status,"files":n,"install_admission":False,"distribution_admission":False}))
