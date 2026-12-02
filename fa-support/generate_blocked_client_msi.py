"""Create a non-installable MSI engineering envelope for an exact F A Support payload."""
import argparse
import hashlib
import json
import stat
import uuid
from pathlib import Path
from generate_installer_identity import load_identity
from prepare_client_cabinet import validate

NS = uuid.UUID("6b68d28c-8c18-4e0b-b5f4-5f19d6e3d9f1")

def guid(name):
    return "{" + str(uuid.uuid5(NS, name)).upper() + "}"

def regular(path, directory=False):
    st=path.lstat()
    if stat.S_ISLNK(st.st_mode) or getattr(st,"st_file_attributes",0)&0x400:
        raise ValueError("Link or reparse point forbidden")
    if not (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode)):
        raise ValueError("Unexpected file type")
    return st

def table(folder,name,cols,types,keys,rows):
    if any(len(row)!=len(cols) or any(c in str(v) for v in row for c in "\t\r\n") for row in rows):
        raise ValueError("Invalid MSI table values")
    lines=[cols,types,[name]+keys]+rows
    (folder/(name+".idt")).write_bytes(("\r\n".join("\t".join(map(str,r)) for r in lines)+"\r\n").encode("cp1252"))

def generate(staged, manifest_path, output, header, expected_paths):
    if output.exists():
        raise ValueError("Output must not exist")
    manifest=json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    if manifest.get("install_admission") is not False or manifest.get("distribution_admission") is not False:
        raise ValueError("Installer and distribution admission must remain false")
    if manifest.get("package_mode") != "BLOCKED_ENGINEERING_ONLY":
        raise ValueError("Blocked engineering package mode required")
    rows=validate(manifest,expected_paths)
    regular(staged,True)
    expected_names={f"F{i:04}" for i in range(1,len(rows)+1)}
    actual={p.name for p in staged.iterdir()}
    if actual!=expected_names:
        raise ValueError("Staged cabinet file inventory mismatch")
    identity=load_identity(header)
    output.mkdir(parents=True)
    tables=output/"tables"; tables.mkdir()
    payload=output/"payload"; payload.mkdir()
    directory_rows=[["TARGETDIR","","SourceDir"],
                    ["LocalAppDataFolder","TARGETDIR","."],
                    ["FixtureDir","LocalAppDataFolder","FASupportEngineeringFixture"]]
    dirids={"":"FixtureDir"}
    def directory(rel):
        if rel not in dirids:
            parent,_,leaf=rel.rpartition("/")
            parent_id=directory(parent)
            did="D"+str(len(dirids)).zfill(4)
            directory_rows.append([did,parent_id,leaf])
            dirids[rel]=did
        return dirids[rel]
    components=[]; file_rows=[]; feature_rows=[]; cabinet=[]
    plan_files=[]
    for i,row in enumerate(rows,1):
        fid=f"F{i:04}"; cid=f"C{i:04}"; source=staged/fid
        regular(source)
        with source.open("rb") as stream:
            data=stream.read(row["size"]+1)
        if len(data)!=row["size"] or hashlib.sha256(data).hexdigest()!=row["sha256"].lower():
            raise ValueError("Staged client payload digest mismatch: "+row["path"])
        (payload/fid).write_bytes(data)
        parent,_,leaf=row["path"].rpartition("/")
        components.append([cid,guid("component/"+row["path"].lower()),directory(parent),0,"",fid])
        file_rows.append([fid,cid,leaf,row["size"],"","",0,i])
        feature_rows.append(["Main",cid])
        cabinet.append(f"payload\\{fid} {fid}")
        plan_files.append({"path":row["path"],"cab_name":fid,"size":row["size"],"sha256":row["sha256"].lower()})
    version=identity["ProductVersion"]
    product=guid("product/"+version)
    package="{"+str(uuid.uuid4()).upper()+"}"
    table(tables,"Property",["Property","Value"],["s72","l0"],["Property"],[
        ["ProductCode",product],["ProductName","F A Support - BLOCKED Engineering Package"],
        ["ProductVersion",version],["ProductLanguage","1033"],["Manufacturer",identity["Manufacturer"]]])
    table(tables,"Directory",["Directory","Directory_Parent","DefaultDir"],["s72","S72","l255"],["Directory"],directory_rows)
    table(tables,"Component",["Component","ComponentId","Directory_","Attributes","Condition","KeyPath"],["s72","S38","s72","i2","S255","S72"],["Component"],components)
    table(tables,"Feature",["Feature","Feature_Parent","Title","Description","Display","Level","Directory_","Attributes"],["s38","S38","L64","L255","I2","i2","S72","i2"],["Feature"],[
        ["Main","","Engineering Fixture","Non-installable F A Support payload",1,1,"FixtureDir",0]])
    table(tables,"FeatureComponents",["Feature_","Component_"],["s38","s72"],["Feature_","Component_"],feature_rows)
    table(tables,"File",["File","Component_","FileName","FileSize","Version","Language","Attributes","Sequence"],["s72","s72","l255","i4","S72","S20","I2","i2"],["File"],file_rows)
    table(tables,"Media",["DiskId","LastSequence","DiskPrompt","Cabinet","VolumeLabel","Source"],["i2","i4","L64","S255","S32","S72"],["DiskId"],[
        [1,len(rows),"","#FASupportClient.cab","",""]])
    table(tables,"LaunchCondition",["Condition","Description"],["s255","l255"],["Condition"],[
        ["0","F A Support engineering package: installation is intentionally disabled."]])
    table(tables,"InstallExecuteSequence",["Action","Condition","Sequence"],["s72","S255","I2"],["Action"],[
        ["LaunchConditions","",100]])
    ddf=[".OPTION EXPLICIT",".Set CabinetNameTemplate=FASupportClient.cab",
         ".Set DiskDirectoryTemplate=.",".Set CompressionType=MSZIP",
         ".Set Cabinet=on",".Set Compress=on",".Set MaxDiskSize=0"]+cabinet
    (output/"payload.ddf").write_bytes(("\r\n".join(ddf)+"\r\n").encode("ascii"))
    plan={"status":"BLOCKED_CLIENT_MSI_PLAN_NOT_ADMITTED","fixture_only":True,"package_mode":"BLOCKED_ENGINEERING_ONLY",
          "source_commit":manifest["source_commit"],"identity":identity,
          "product_code":product,"package_code":package,"files":plan_files,
          "install_admission":False,"distribution_admission":False}
    (output/"package-plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    return plan

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--staged",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--header",type=Path,default=Path(__file__).with_name("windows-release.h"))
    a=p.parse_args()
    expected=json.loads(Path(__file__).with_name("windows-client-paths.json").read_text(encoding="utf-8"))["paths"]
    print(json.dumps(generate(a.staged,a.manifest,a.output,a.header,expected),indent=2))
