"""Author the dedicated transactional Windows MSI, with admission closed."""
import argparse
import json
import uuid
from pathlib import Path
from generate_installer_identity import load_identity
from generate_blocked_client_msi import table
from prepare_client_cabinet import validate, verify_extracted

NS = uuid.UUID("8be3190d-980e-40ad-9c99-1e794bf0472c")
def guid(name):
    return "{"+str(uuid.uuid5(NS,"release/"+name)).upper()+"}"

MARKER = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\FASupport"
SERVICE = r"SYSTEM\CurrentControlSet\Services\FASupport"
PROTOCOL = r"SOFTWARE\Classes\fasupport"

def contract(manifest, expected, identity):
    if manifest.get("package_mode")!="BLOCKED_ENGINEERING_ONLY":
        raise ValueError("Engineering-only manifest required")
    rows=validate(manifest,expected)
    if "FASupport.exe" not in expected:
        raise ValueError("Main client missing")
    dirs=[["TARGETDIR","","SourceDir"],["ProgramFiles64Folder","TARGETDIR","."],
          ["FaInstallDir","ProgramFiles64Folder","FASupport"]]
    dirids={"":"FaInstallDir"}
    def directory(rel):
        if rel not in dirids:
            parent,_,leaf=rel.rpartition("/")
            pid=directory(parent)
            did=f"D{len(dirids):04}"
            dirs.append([did,pid,leaf]);dirids[rel]=did
        return dirids[rel]
    components=[];files=[];features=[];bound=[]
    for i,row in enumerate(rows,1):
        path=row["path"];parent,_,leaf=path.rpartition("/")
        fid=f"F{i:04}";cid=f"C{i:04}"
        components.append([cid,guid("component/"+path.lower()),directory(parent),256,"",fid])
        files.append([fid,cid,leaf,row["size"],"","",16384,i])
        features.append(["Main",cid])
        bound.append({"path":path,"size":row["size"],"sha256":row["sha256"].lower(),"cab_name":fid})
        if path=="FASupport.exe":main=(fid,cid)
    fid,cid=main
    components.extend([["CMarker",guid("marker"),"FaInstallDir",260,"","RLocation"],
                       ["CProtocol",guid("protocol"),"FaInstallDir",260,"","RProtocol"]])
    features.extend([["Main","CMarker"],["Main","CProtocol"]])
    product=guid("product/"+identity["ProductVersion"])
    specs={}
    def add(name,columns,types,keys,values):
        specs[name]=(columns.split(),types.split(),keys.split(),values)
    add("Property","Property Value","s72 l0","Property",[
        ["ProductCode",product],["ProductName","F A Support - BLOCKED Transactional Candidate"],
        ["ProductVersion",identity["ProductVersion"]],["ProductLanguage","1033"],
        ["Manufacturer",identity["Manufacturer"]],["UpgradeCode",guid("upgrade")],
        ["ALLUSERS","1"],["ARPNOMODIFY","1"],["ARPNOREPAIR","1"]])
    add("Directory","Directory Directory_Parent DefaultDir","s72 S72 l255","Directory",dirs)
    add("Component","Component ComponentId Directory_ Attributes Condition KeyPath","s72 S38 s72 i2 S255 S72","Component",components)
    add("Feature","Feature Feature_Parent Title Description Display Level Directory_ Attributes","s38 S38 L64 L255 I2 i2 S72 i2","Feature",[
        ["Main","","F A Support","Dedicated Windows client candidate",1,1,"FaInstallDir",0]])
    add("FeatureComponents","Feature_ Component_","s38 s72","Feature_ Component_",features)
    add("File","File Component_ FileName FileSize Version Language Attributes Sequence","s72 s72 l255 i4 S72 S20 I2 i2","File",files)
    add("Media","DiskId LastSequence DiskPrompt Cabinet VolumeLabel Source","i2 i4 L64 S255 S32 S72","DiskId",[
        [1,len(files),"","#FASupportClient.cab","",""]])
    add("Registry","Registry Root Key Name Value Component_","s72 i2 l255 L255 L0 s72","Registry",[
        ["RLocation",2,MARKER,"InstallLocation","[FaInstallDir]","CMarker"],
        ["RHidden",2,MARKER,"SystemComponent","#1","CMarker"],
        ["RProtocol",2,PROTOCOL,"","URL:F A Support","CProtocol"],
        ["RProtocolFlag",2,PROTOCOL,"URL Protocol","","CProtocol"],
        ["RProtocolCommand",2,PROTOCOL+r"\shell\open\command","",'"[#'+fid+']"',"CProtocol"]])
    add("ServiceInstall","ServiceInstall Name DisplayName ServiceType StartType ErrorControl LoadOrderGroup Dependencies StartName Password Arguments Component_ Description","s72 s255 L255 i4 i4 i4 S255 S255 S255 S255 S255 s72 L255","ServiceInstall",[
        ["SvcFASupport","FASupport","F A Support Service",16,3,1,"","","","","--service",cid,"Dedicated F A Support service"]])
    add("ServiceControl","ServiceControl Name Event Arguments Wait Component_","s72 l255 i2 L255 I2 s72","ServiceControl",[
        ["SvcRemove","FASupport",160,"",1,cid]])
    add("Signature","Signature FileName MinVersion MaxVersion MinSize MaxSize MinDate MaxDate Languages","s72 s255 S20 S20 I4 I4 I4 I4 S255","Signature",[])
    add("RegLocator","Signature_ Root Key Name Type","s72 i2 s255 S255 I2","Signature_",[
        ["FaExistingMarker",2,MARKER,"InstallLocation",18],
        ["FaExistingService",2,SERVICE,"ImagePath",18],
        ["FaExistingProtocol",2,PROTOCOL+r"\shell\open\command","",18],
        ["FaExistingUserProtocol",1,PROTOCOL+r"\shell\open\command","",2]])
    add("AppSearch","Property Signature_","s72 s72","Property",[
        ["FA_EXISTING_MARKER","FaExistingMarker"],["FA_EXISTING_SERVICE","FaExistingService"],
        ["FA_EXISTING_PROTOCOL","FaExistingProtocol"],["FA_EXISTING_USER_PROTOCOL","FaExistingUserProtocol"]])
    # The unconditional block is deliberate. No argument or build switch removes it.
    add("LaunchCondition","Condition Description","s255 l255","Condition",[
        ["0","Transactional candidate: installation is not admitted."],
        ["VersionNT64","Windows x64 required."],
        ["Installed OR (Privileged AND NOT FA_EXISTING_MARKER AND NOT FA_EXISTING_SERVICE AND NOT FA_EXISTING_PROTOCOL AND NOT FA_EXISTING_USER_PROTOCOL)","Installation collision or insufficient privilege."]])
    seq=[("AppSearch",50),("LaunchConditions",100),("CostInitialize",800),("FileCost",900),
         ("CostFinalize",1000),("InstallValidate",1400),("InstallInitialize",1500),
         ("ProcessComponents",1600),("UnpublishFeatures",1800),("StopServices",1900),
         ("DeleteServices",2000),("RemoveRegistryValues",2600),("RemoveFiles",3500),
         ("RemoveFolders",3600),("InstallFiles",4000),("WriteRegistryValues",5000),
         ("InstallServices",5800),("RegisterUser",6000),("RegisterProduct",6100),
         ("PublishFeatures",6300),("PublishProduct",6400),("InstallFinalize",6600)]
    add("InstallExecuteSequence","Action Condition Sequence","s72 S255 I2","Action",[[a,"",n] for a,n in seq])
    return specs,{"status":"TRANSACTIONAL_MSI_PLAN_BLOCKED","source_commit":manifest["source_commit"],
                  "identity":identity,"product_code":product,"files":bound,
                  "install_admission":False,"distribution_admission":False}

def generate(manifest,expected,identity,extracted,output):
    specs,plan=contract(manifest,expected,identity)
    verify_extracted(plan["files"],extracted)
    output.mkdir(parents=True,exist_ok=False)
    tables=output/"tables";tables.mkdir()
    for name,(columns,types,keys,rows) in specs.items():
        table(tables,name,columns,types,keys,rows)
    plan["package_code"]="{"+str(uuid.uuid4()).upper()+"}"
    (output/"package-plan.json").write_text(json.dumps(plan,indent=2)+"\n",encoding="utf-8")
    return plan

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("manifest","extracted","output"):p.add_argument("--"+arg,type=Path,required=True)
    a=p.parse_args()
    root=Path(__file__).parent
    manifest=json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    expected=json.loads((root/"windows-client-paths.json").read_text(encoding="utf-8"))["paths"]
    print(json.dumps(generate(manifest,expected,load_identity(root/"windows-release.h"),a.extracted,a.output),indent=2))
