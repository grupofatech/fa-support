"""Read-only post-extraction audit of a quiescent trusted engineering tree.

This is not a runtime extraction mechanism or a race-free launch authorization.
It never creates, removes, extracts, executes or repairs payload files.
"""
import argparse
import hashlib
import json
from pathlib import Path
from audit_portable_blob import manifest_inventory, normalize
from generate_blocked_msi_fixture import check_regular

def verify_tree(root,manifest):
    expected,dirs=manifest_inventory(manifest)
    root=Path(root).absolute()
    # Reject a redirected root or ancestor before walking the tree.
    for folder in reversed((root,*root.parents)):
        check_regular(folder,True)
    seen=set()
    visited=set()
    pending=[(root,"")]
    while pending:
        folder,prefix=pending.pop()
        check_regular(folder,True)
        for child in folder.iterdir():
            rel=prefix+child.name
            key=normalize(rel)
            if key in visited:
                raise ValueError("Case-insensitive tree collision: "+rel)
            visited.add(key)
            if key in dirs:
                check_regular(child,True)
                pending.append((child,rel+"/"))
                continue
            if key not in expected:
                raise ValueError("Unexpected tree entry: "+rel)
            stat=check_regular(child)
            row=expected[key]
            if stat.st_size!=row["size"]:
                raise ValueError("File size mismatch: "+rel)
            with child.open("rb") as f:
                data=f.read(row["size"]+1)
            if len(data)!=row["size"] or hashlib.sha256(data).hexdigest()!=row["sha256"].lower():
                raise ValueError("File digest mismatch: "+rel)
            seen.add(key)
    if seen!=set(expected):
        raise ValueError("Missing tree entries: "+repr(sorted(set(expected)-seen)))
    return {"status":"PORTABLE_TREE_AUDIT_PASS_NOT_ADMITTED","files":len(seen),
            "bytes":sum(r["size"] for r in expected.values()),
            "install_admission":False,"distribution_admission":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tree",type=Path)
    p.add_argument("manifest",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    check_regular(a.manifest)
    result=verify_tree(a.tree,json.loads(a.manifest.read_text(encoding="utf-8-sig")))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(result,indent=2))
