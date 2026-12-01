"""Portable MSI table authoring for blocked, inert engineering fixtures only."""
import argparse
import hashlib
import json
import os
import re
import stat
import uuid
from pathlib import Path
from generate_installer_identity import load_identity

NS = uuid.UUID("5b91f091-93b8-4c69-88b8-90aa929335a4")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1,10)), *(f"LPT{i}" for i in range(1,10))}
def guid(name):
    return "{" + str(uuid.uuid5(NS, name)).upper() + "}"

def check_regular(p, directory=False):
    s = p.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s,"st_file_attributes",0) & 0x400:
        raise ValueError("Link or reparse point forbidden")
    if not (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)):
        raise ValueError("Unexpected file type")
    return s

def validate(payload, manifest):
    if manifest.get("install_admission") is not False or manifest.get("fixture_only") is not True:
        raise ValueError("Only explicitly blocked fixture manifests are accepted")
    entries = manifest["files"]
    if not isinstance(entries,list) or not 1 <= len(entries) <= 100:
        raise ValueError("Fixture file count out of range")
    check_regular(payload,True)
    seen=set()
    dirs={}
    result=[]
    for f in entries:
        rel=f["path"]
        if not isinstance(rel,str) or not rel.isascii():
            raise ValueError("Invalid fixture path")
        parts=rel.split("/")
        if any(not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_. -]{0,79}",x) or x.endswith((".", " ")) or x.split(".")[0].upper() in RESERVED for x in parts):
            raise ValueError("Invalid Windows path")
        if not parts[-1].lower().endswith(".txt"):
            raise ValueError("Only inert text fixtures are accepted")
        if rel.lower() in seen:
            raise ValueError("Duplicate case-insensitive path")
        seen.add(rel.lower())
        p=payload
        for i,part in enumerate(parts):
            p=p/part
            check_regular(p,i<len(parts)-1)
            if i<len(parts)-1:
                name="/".join(parts[:i+1])
                if dirs.setdefault(name.lower(),name)!=name:
                    raise ValueError("Directory case collision")
        size=f["size"]
        digest=f["sha256"]
        if type(size) is not int or not 0<=size<=1048576 or not isinstance(digest,str) or not re.fullmatch(r"[0-9a-fA-F]{64}",digest):
            raise ValueError("Invalid size or digest")
        with p.open("rb") as stream:
            content=stream.read(1048577)
        if len(content)!=size or hashlib.sha256(content).hexdigest()!=digest.lower():
            raise ValueError("Fixture integrity mismatch")
        try: content.decode("utf-8")
        except UnicodeDecodeError as e: raise ValueError("Fixture is not UTF-8 text") from e
        if content.startswith(b"MZ") or b"\0" in content:
            raise ValueError("Non-text payload forbidden")
        result.append((rel,content))
    return sorted(result,key=lambda x:x[0].lower())

def generate(payload, manifest_path, output, header):
    payload=payload.absolute()
    manifest=json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    identity=load_identity(header)
    files=validate(payload,manifest)
    if output.exists(): raise ValueError("Output already exists")
    output.mkdir(parents=True)
    tables=output/"tables"; tables.mkdir()
    staging=output/"fixture"; staging.mkdir()
    def table(name,cols,types,keys,rows):
        if any(len(row)!=len(cols) or any(c in str(v) for v in row for c in "\t\r\n") for row in rows):
            raise ValueError("Invalid MSI table values")
        lines=[cols,types,[name]+keys]+rows
        (tables/(name+".idt")).write_bytes(("\r\n".join("\t".join(map(str,x)) for x in lines)+"\r\n").encode("cp1252"))
    directory_rows=[["TARGETDIR","","SourceDir"],["LocalAppDataFolder","TARGETDIR","."],["FixtureDir","LocalAppDataFolder","FASupportFixture"]]
    dirids={"":"FixtureDir"}
    def directory(rel):
        if rel not in dirids:
            parent,_,leaf=rel.rpartition("/")
            pid=directory(parent)
            did="D"+str(len(dirids)).zfill(4)
            directory_rows.append([did,pid,leaf]);dirids[rel]=did
        return dirids[rel]
    components=[];file_rows=[];features=[];cab=[]
    for i,(rel,content) in enumerate(files,1):
        parent,_,leaf=rel.rpartition("/")
        fid=f"F{i:04}";cid=f"C{i:04}"
        (staging/fid).write_bytes(content)
        components.append([cid,guid("fixture/component/"+rel.lower()),directory(parent),0,"",fid])
        file_rows.append([fid,cid,leaf,len(content),"","",16384,i])
        features.append(["Main",cid]);cab.append(f"fixture\\{fid} {fid}")
    version=identity["ProductVersion"]
    product=guid("fixture/product/"+version)
    package="{"+str(uuid.uuid4()).upper()+"}"
    table("Property",["Property","Value"],["s72","l0"],["Property"],[["ProductCode",product],["ProductName",identity["ProductName"]+" - Engineering Fixture"],["ProductVersion",version],["ProductLanguage","1033"],["Manufacturer",identity["Manufacturer"]]])
    table("Directory",["Directory","Directory_Parent","DefaultDir"],["s72","S72","l255"],["Directory"],directory_rows)
    table("Component",["Component","ComponentId","Directory_","Attributes","Condition","KeyPath"],["s72","S38","s72","i2","S255","S72"],["Component"],components)
    table("Feature",["Feature","Feature_Parent","Title","Description","Display","Level","Directory_","Attributes"],["s38","S38","L64","L255","I2","i2","S72","i2"],["Feature"],[["Main","","Fixture","Inert engineering fixture",1,1,"FixtureDir",0]])
    table("FeatureComponents",["Feature_","Component_"],["s38","s72"],["Feature_","Component_"],features)
    table("File",["File","Component_","FileName","FileSize","Version","Language","Attributes","Sequence"],["s72","s72","l255","i4","S72","S20","I2","i2"],["File"],file_rows)
    table("Media",["DiskId","LastSequence","DiskPrompt","Cabinet","VolumeLabel","Source"],["i2","i4","L64","S255","S32","S72"],["DiskId"],[[1,len(files),"","#FASupportFixture.cab","",""]])
    table("LaunchCondition",["Condition","Description"],["s255","l255"],["Condition"],[["0","Engineering fixture: installation forbidden."]])
    # Deliberately no install actions, services, registry writes, elevation, or custom actions.
    table("InstallExecuteSequence",["Action","Condition","Sequence"],["s72","S255","I2"],["Action"],[["LaunchConditions","",100]])
    ddf=[".OPTION EXPLICIT",".Set CabinetNameTemplate=FASupportFixture.cab",".Set DiskDirectoryTemplate=.",".Set CompressionType=MSZIP",".Set Cabinet=on",".Set Compress=on",".Set MaxDiskSize=0"]+cab
    (output/"payload.ddf").write_bytes(("\r\n".join(ddf)+"\r\n").encode("ascii"))
    plan={"status":"FIXTURE_BLOCKED","fixture_only":True,"install_admission":False,"distribution_admission":False,"product_code":product,"package_code":package,"identity":identity,"files":len(files),"manifest_sha256":hashlib.sha256(manifest_path.read_bytes()).hexdigest()}
    (output/"package-plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    return plan

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--payload",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--header",type=Path,default=Path(__file__).with_name("windows-release.h"))
    a=p.parse_args()
    print(json.dumps(generate(a.payload,a.manifest,a.output,a.header),indent=2))
