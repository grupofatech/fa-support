import ctypes as c
from ctypes import wintypes as w
import hashlib,json,sys
from pathlib import Path
u=c.c_uint
dll=c.WinDLL("msi.dll",use_last_error=True)
for name,types in [
 ("MsiOpenDatabaseW",[w.LPCWSTR,w.LPCWSTR,c.POINTER(u)]),
 ("MsiDatabaseOpenViewW",[u,w.LPCWSTR,c.POINTER(u)]),
 ("MsiViewExecute",[u,u]),("MsiViewFetch",[u,c.POINTER(u)]),
 ("MsiRecordReadStream",[u,u,c.c_void_p,c.POINTER(u)]),
 ("MsiRecordGetStringW",[u,u,w.LPWSTR,c.POINTER(u)]),
 ("MsiCloseHandle",[u])]:
    fn=getattr(dll,name); fn.argtypes=types; fn.restype=u
def check(code):
    if code: raise OSError(code,"MSI API")
def query(path,sql,stream=False):
    db=u();view=u();record=u()
    try:
        check(dll.MsiOpenDatabaseW(str(path),None,c.byref(db)))
        check(dll.MsiDatabaseOpenViewW(db.value,sql,c.byref(view)))
        check(dll.MsiViewExecute(view.value,0))
        rows=[]
        while True:
            rc=dll.MsiViewFetch(view.value,c.byref(record))
            if rc==259: break
            check(rc)
            if stream:
                h=hashlib.sha256(); size=0; buf=c.create_string_buffer(65536)
                while True:
                    n=u(len(buf));check(dll.MsiRecordReadStream(record.value,1,buf,c.byref(n)))
                    if not n.value:break
                    h.update(buf.raw[:n.value]);size+=n.value
                rows.append({"sha256":h.hexdigest(),"bytes":size})
            else:
                buf=c.create_unicode_buffer(4096); n=u(len(buf))
                check(dll.MsiRecordGetStringW(record.value,1,buf,c.byref(n)))
                rows.append(buf.value)
            dll.MsiCloseHandle(record.value); record=u()
        return rows
    finally:
        for handle in (record,view,db):
            if handle.value: dll.MsiCloseHandle(handle.value)
out=Path(sys.argv[1])
msi=out/"FASupportFixture-BLOCKED.msi"
tables=query(msi,"SELECT \x60Name\x60 FROM \x60_Tables\x60")
expected={"Property","Directory","Component","Feature","FeatureComponents","File","Media","LaunchCondition","InstallExecuteSequence"}
if set(tables)!=expected: raise ValueError("Unexpected tables: "+str(tables))
conditions=query(msi,"SELECT \x60Condition\x60 FROM \x60LaunchCondition\x60")
actions=query(msi,"SELECT \x60Action\x60 FROM \x60InstallExecuteSequence\x60")
files=query(msi,"SELECT \x60FileName\x60 FROM \x60File\x60")
cab=query(msi,"SELECT \x60Data\x60 FROM \x60_Streams\x60 WHERE \x60Name\x60 = 'FASupportFixture.cab'",True)
expected_cab=hashlib.sha256((out/"FASupportFixture.cab").read_bytes()).hexdigest()
if conditions!=["0"] or actions!=["LaunchConditions"] or sorted(files)!=["hello.txt","readme.txt"] or len(cab)!=1 or cab[0]["sha256"]!=expected_cab:
    raise ValueError("MSI fixture gate failed")
print(json.dumps({"status":"FIXTURE_MSI_STATIC_GATE_PASS","tables":sorted(tables),"conditions":conditions,"actions":actions,"files":files,"cabinet":cab[0],"distribution_admission":False},indent=2))