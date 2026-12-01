"""Verify the versioned generated bridge and Windows build input contract."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
LOCK=ROOT/"fa-support"/"windows-source-integrity.json"
def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
def verify():
    lock=json.loads(LOCK.read_text(encoding="utf-8-sig"))
    for name,expected in lock["sha256_lf"].items():
        if digest(ROOT/name)!=expected:
            raise ValueError("Source input changed: "+name)
    return {"status":"WINDOWS_SOURCE_INTEGRITY_PASS","files":len(lock["sha256_lf"]),"release_admission":False}
if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
