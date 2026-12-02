"""Read-only audit of a trusted local portable engineering blob, never release approval."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from generate_blocked_msi_fixture import RESERVED, check_regular

MAGIC=b"rustdesk"
MAX_FILE=128*1024*1024
MAX_TOTAL=256*1024*1024

def normalize(path):
    path=path.replace("\\","/")
    if path.startswith("./"):
        path=path[2:]
    if not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_. -]{0,79}",p)
               and not p.endswith((".", " ")) and p.split(".")[0].upper() not in RESERVED
               for p in path.split("/")):
        raise ValueError("Unsafe portable path")
    return path.lower()

def audit(blob,manifest):
    import brotli
    if manifest.get("distribution_admission") is not False or manifest.get("install_admission",False) is not False:
        raise ValueError("Engineering-only manifest required")
    expected={}
    for row in manifest["files"]:
        name=normalize(row["path"])
        if name in expected or type(row["size"]) is not int or not 0<row["size"]<=MAX_FILE or not re.fullmatch(r"[a-fA-F0-9]{64}",row["sha256"]):
            raise ValueError("Invalid manifest member")
        expected[name]=row
    if not 1<=len(expected)<=200 or sum(r["size"] for r in expected.values())>MAX_TOTAL:
        raise ValueError("Invalid manifest bounds")
    if len(blob)>MAX_TOTAL or not blob.startswith(MAGIC):
        raise ValueError("Invalid blob header or size")
    pos=len(MAGIC)
    seen=set()
    def take(n):
        nonlocal pos
        if n<0 or pos+n>len(blob):
            raise ValueError("Truncated blob")
        result=blob[pos:pos+n];pos+=n
        return result
    while blob[pos:pos+len(MAGIC)]!=MAGIC:
        n=int.from_bytes(take(4),"big")
        if not 1<=n<=4096:
            raise ValueError("Invalid path length")
        name=normalize(take(n).decode("utf-8"))
        if name not in expected or name in seen:
            raise ValueError("Unexpected or duplicate blob member: "+name)
        n=int.from_bytes(take(4),"big")
        if not 1<=n<=MAX_FILE:
            raise ValueError("Invalid compressed size")
        data=take(n)
        checksum=take(32)
        row=expected[name]
        decoder=brotli.Decompressor()
        sha=hashlib.sha256();md5=hashlib.md5();size=0
        for i in range(0,len(data),16384):
            part=decoder.process(data[i:i+16384]);size+=len(part)
            if size>row["size"]:
                raise ValueError("Decompressed size exceeds manifest")
            sha.update(part);md5.update(part)
        if not decoder.is_finished() or size!=row["size"] or sha.hexdigest()!=row["sha256"].lower() or md5.hexdigest().encode("ascii")!=checksum:
            raise ValueError("Payload hash or size mismatch: "+name)
        seen.add(name)
    take(len(MAGIC))
    exe=normalize(blob[pos:].decode("utf-8"))
    if exe!="fasupport.exe" or exe not in seen or seen!=set(expected):
        raise ValueError("Unexpected entry point or inventory mismatch")
    return {"status":"PORTABLE_BLOB_AUDIT_PASS_NOT_ADMITTED","files":len(seen),
            "uncompressed_bytes":sum(r["size"] for r in expected.values()),
            "blob_sha256":hashlib.sha256(blob).hexdigest(),"entry_point":exe,
            "install_admission":False,"distribution_admission":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("blob",type=Path);p.add_argument("manifest",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    check_regular(a.blob);check_regular(a.manifest)
    if a.blob.stat().st_size>MAX_TOTAL:
        raise ValueError("Blob size exceeds audit bound")
    result=audit(a.blob.read_bytes(),json.loads(a.manifest.read_text(encoding="utf-8-sig")))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(result,indent=2))
