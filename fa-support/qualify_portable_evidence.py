"""Read-only joint engineering evidence gate, not a runtime launch guard."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_portable_blob import audit, MAX_TOTAL
from verify_portable_tree import verify_tree
from generate_blocked_msi_fixture import check_regular

def qualify(blob_path, tree_path, manifest_path):
    check_regular(manifest_path)
    check_regular(blob_path)
    if blob_path.stat().st_size>MAX_TOTAL:
        raise ValueError("Blob exceeds qualification bound")
    raw=manifest_path.read_bytes()
    manifest=json.loads(raw.decode("utf-8-sig"))
    blob_result=audit(blob_path.read_bytes(),manifest)
    tree_result=verify_tree(tree_path,manifest)
    if (blob_result["files"],blob_result["uncompressed_bytes"])!=(tree_result["files"],tree_result["bytes"]):
        raise ValueError("Engineering evidence disagrees")
    return {"status":"PORTABLE_JOINT_AUDIT_PASS_NOT_ADMITTED",
            "manifest_sha256":hashlib.sha256(raw).hexdigest(),
            "blob":blob_result,"tree":tree_result,
            "runtime_integration":False,"install_admission":False,"distribution_admission":False}

def record(blob,tree,manifest,output):
    # Do not emit a success receipt until both read-only checks finish.
    if output.exists():
        raise FileExistsError(str(output))
    result=qualify(blob,tree,manifest)
    with output.open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2)
        stream.write("\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("blob",type=Path)
    p.add_argument("tree",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(record(a.blob,a.tree,a.manifest,a.output),indent=2))
