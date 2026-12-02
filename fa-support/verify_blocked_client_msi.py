"""Read-only verifier for a deliberately non-installable F A Support MSI."""
import ctypes as c
from ctypes import wintypes as w
import hashlib,json,sys
from prepare_client_cabinet import bind_package_plan, verify_extracted
from pathlib import Path
u=c.c_uint
dll=c.WinDLL("msi.dll",use_last_error=True)
for name,types in [("MsiOpenDatabaseW",[w.LPCWSTR,w.LPCWSTR,c.POINTER(u)]),("MsiDatabaseOpenViewW",[u,w.LPCWSTR,c.POINTER(u)]),("MsiViewExecute",[u,u]),("MsiViewFetch",[u,c.POINTER(u)]),("MsiRecordReadStream",[u,u,c.c_void_p,c.POINTER(u)]),("MsiRecordGetStringW",[u,u,w.LPWSTR,c.POINTER(u)]),("MsiRecordGetInteger",[u,u]),("MsiCloseHandle",[u])]:
 fn=getattr(dll,name);fn.argtypes=types;fn.restype=c.c_int if name=="MsiRecordGetInteger" else u
def check(code):
 if code:raise OSError(code,"Windows Installer API")
def query(path,sql,kinds):
 db=u();view=u();record=u()
 try:
  check(dll.MsiOpenDatabaseW(str(path),None,c.byref(db)));check(dll.MsiDatabaseOpenViewW(db.value,sql,c.byref(view)));check(dll.MsiViewExecute(view.value,0));rows=[]
  while True:
   rc=dll.MsiViewFetch(view.value,c.byref(record))
   if rc==259:break
   check(rc);row=[]
   for index,kind in enumerate(kinds,1):
    if kind=="int":row.append(dll.MsiRecordGetInteger(record.value,index))
    else:
     buf=c.create_unicode_buffer(4096);n=u(len(buf));check(dll.MsiRecordGetStringW(record.value,index,buf,c.byref(n)));row.append(buf.value)
   rows.append(row);dll.MsiCloseHandle(record.value);record=u()
  return rows
 finally:
  for handle in (record,view,db):
   if handle.value:dll.MsiCloseHandle(handle.value)
def stream_hash(path,sql):
 db=u();view=u();record=u()
 try:
  check(dll.MsiOpenDatabaseW(str(path),None,c.byref(db)));check(dll.MsiDatabaseOpenViewW(db.value,sql,c.byref(view)));check(dll.MsiViewExecute(view.value,0))
  rc=dll.MsiViewFetch(view.value,c.byref(record))
  if rc==259:raise ValueError("Cabinet stream absent")
  check(rc);h=hashlib.sha256();size=0;buf=c.create_string_buffer(65536)
  while True:
   n=u(len(buf));check(dll.MsiRecordReadStream(record.value,1,buf,c.byref(n)))
   if not n.value:break
   h.update(buf.raw[:n.value]);size+=n.value
  return h.hexdigest(),size
 finally:
  for handle in (record,view,db):
   if handle.value:dll.MsiCloseHandle(handle.value)
def main(root,manifest_path):
 msi=root/"FASupportClient-BLOCKED.msi";cab=root/"FASupportClient.cab"
 manifest=json.loads(manifest_path.read_text(encoding="utf-8-sig"));plan=json.loads((root/"package-plan.json").read_text(encoding="utf-8"))
 if manifest.get("package_mode")!="BLOCKED_ENGINEERING_ONLY" or manifest.get("install_admission") is not False or manifest.get("distribution_admission") is not False:raise ValueError("Manifest admission boundary failed")
 if plan.get("status")!="BLOCKED_CLIENT_MSI_PLAN_NOT_ADMITTED" or plan.get("fixture_only") is not True or plan.get("install_admission") is not False or plan.get("distribution_admission") is not False:raise ValueError("MSI plan admission boundary failed")
 paths=json.loads(Path(__file__).with_name("windows-client-paths.json").read_text(encoding="utf-8"))["paths"]
 bound=bind_package_plan(manifest,plan,paths)
 verify_extracted(bound,root/"extracted")
 tables=query(msi,"SELECT `Name` FROM `_Tables`",["str"]);allowed={"Property","Directory","Component","Feature","FeatureComponents","File","Media","LaunchCondition","InstallExecuteSequence"}
 if set(x[0] for x in tables)!=allowed:raise ValueError("Unexpected MSI tables: "+str(tables))
 conditions=query(msi,"SELECT `Condition` FROM `LaunchCondition`",["str"]);actions=query(msi,"SELECT `Action`,`Condition`,`Sequence` FROM `InstallExecuteSequence`",["str","str","int"])
 if conditions!=[["0"]] or actions!=[["LaunchConditions","",100]]:raise ValueError("MSI is not unconditionally blocked")
 props={k:v for k,v in query(msi,"SELECT `Property`,`Value` FROM `Property`",["str","str"])}
 if props.get("ProductName")!="F A Support - BLOCKED Engineering Package" or props.get("ProductVersion")!=plan["identity"]["ProductVersion"] or props.get("Manufacturer")!=plan["identity"]["Manufacturer"] or props.get("ProductLanguage")!="1033":raise ValueError("MSI identity mismatch")
 dirs={r[0]:{"parent":r[1],"name":r[2].split("|")[-1]} for r in query(msi,"SELECT `Directory`,`Directory_Parent`,`DefaultDir` FROM `Directory`",["str","str","str"])}
 if "FixtureDir" not in dirs:raise ValueError("Fixture root missing")
 def dirpath(did,trail=()):
  if did=="FixtureDir":return ""
  if did in trail or did not in dirs:raise ValueError("Invalid directory tree")
  row=dirs[did];parent=dirpath(row["parent"],trail+(did,));return "/".join(x for x in (parent,row["name"]) if x and x!=".")
 components={r[0]:r[1] for r in query(msi,"SELECT `Component`,`Directory_` FROM `Component`",["str","str"])}
 files=query(msi,"SELECT `File`,`Component_`,`FileName`,`FileSize` FROM `File`",["str","str","str","int"]);actual={}
 for fid,cid,name,size in files:
  if cid not in components:raise ValueError("Orphan file component")
  path="/".join(x for x in (dirpath(components[cid]),name.split("|")[-1]) if x)
  if path.lower() in (x.lower() for x in actual):raise ValueError("Duplicate MSI path")
  actual[path]={"size":size,"file_id":fid}
 expected={r["path"]:r for r in plan["files"]}
 if set(actual)!=set(expected) or len(files)!=len(plan["files"]):raise ValueError("MSI file inventory mismatch")
 for path,row in expected.items():
  if actual[path]["size"]!=row["size"] or actual[path]["file_id"]!=row["cab_name"]:raise ValueError("MSI file size or cabinet ID mismatch: "+path)
 component_rows=query(msi,"SELECT `Component` FROM `Component`",["str"]);feature=query(msi,"SELECT `Feature` FROM `Feature`",["str"]);feature_components=query(msi,"SELECT `Feature_`,`Component_` FROM `FeatureComponents`",["str","str"])
 if len(component_rows)!=len(files) or feature!=[["Main"]] or set(map(tuple,feature_components))!={("Main",cid) for cid in components} or len(feature_components)!=len(files):raise ValueError("MSI feature/component graph mismatch")
 media=query(msi,"SELECT `DiskId`,`LastSequence`,`Cabinet` FROM `Media`",["int","int","str"])
 if media!=[[1,len(files),"#FASupportClient.cab"]]:raise ValueError("MSI cabinet media mismatch")
 digest,size=stream_hash(msi,"SELECT `Data` FROM `_Streams` WHERE `Name` = 'FASupportClient.cab'")
 expected_digest=hashlib.sha256(cab.read_bytes()).hexdigest()
 if digest!=expected_digest or size!=cab.stat().st_size:raise ValueError("Embedded cabinet mismatch")
 print(json.dumps({"status":"BLOCKED_CLIENT_MSI_STATIC_GATE_PASS_NOT_ADMITTED","files":len(files),"bytes":sum(r["size"] for r in plan["files"]),"cabinet_sha256":digest,"embedded_cabinet_bytes":size,"msi_sha256":hashlib.sha256(msi.read_bytes()).hexdigest(),"tables":sorted(allowed),"install_admission":False,"distribution_admission":False},indent=2))
if __name__=="__main__":
 if len(sys.argv)!=3:raise SystemExit("usage: verify_blocked_client_msi.py OUTPUT_DIR MANIFEST")
 main(Path(sys.argv[1]),Path(sys.argv[2]))
