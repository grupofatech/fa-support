"""Read-only exact contract check for the blocked transactional MSI."""
import hashlib,json,sys
from pathlib import Path
from generate_installer_identity import load_identity
from generate_transactional_client_msi import contract
from prepare_client_cabinet import verify_extracted
from verify_blocked_client_msi import query,stream_hash

def verify(root,manifest_path):
    base=Path(__file__).parent
    manifest=json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    expected=json.loads((base/"windows-client-paths.json").read_text(encoding="utf-8"))["paths"]
    specs,plan=contract(manifest,expected,load_identity(base/"windows-release.h"))
    disk_plan=json.loads((root/"package-plan.json").read_text(encoding="utf-8"))
    if {k:v for k,v in disk_plan.items() if k!="package_code"}!=plan:
        raise ValueError("Transactional plan mismatch")
    verify_extracted(plan["files"],root/"extracted")
    msi=root/"FASupportTransactional-BLOCKED.msi"
    q=lambda name:chr(96)+name+chr(96)
    names=query(msi,"SELECT "+q("Name")+" FROM "+q("_Tables"),["str"])
    if {r[0] for r in names}!=set(specs):
        raise ValueError("Unexpected transactional MSI tables")
    for name,(cols,types,keys,rows) in specs.items():
        actual=query(msi,"SELECT "+",".join(map(q,cols))+" FROM "+q(name),
                     ["int" if t.lower().startswith("i") else "str" for t in types])
        if sorted(actual)!=sorted(rows):
            raise ValueError("MSI table mismatch: "+name)
    cab=root/"FASupportClient.cab"
    digest,size=stream_hash(msi,"SELECT "+q("Data")+" FROM "+q("_Streams")+" WHERE "+q("Name")+" = 'FASupportClient.cab'")
    if size!=cab.stat().st_size or digest!=hashlib.sha256(cab.read_bytes()).hexdigest():
        raise ValueError("Embedded cabinet mismatch")
    return {"status":"TRANSACTIONAL_MSI_STATIC_GATE_PASS_BLOCKED","files":len(plan["files"]),
            "tables":len(specs),"cabinet_sha256":digest,"msi_sha256":hashlib.sha256(msi.read_bytes()).hexdigest(),
            "install_admission":False,"distribution_admission":False}

if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
