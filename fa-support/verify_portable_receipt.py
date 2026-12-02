"""Validate a completed engineering receipt against independently supplied pins.

This is evidence validation only. It does not authorize installation, launch,
signing or distribution, and is not proof of current filesystem contents.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from audit_portable_blob import manifest_inventory
from generate_blocked_msi_fixture import check_regular

MAX_JSON=2*1024*1024

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: "+key)
        result[key]=value
    return result

def reject_constant(value):
    raise ValueError("Nonstandard JSON number: "+value)

def load_document(path):
    check_regular(path)
    with path.open("rb") as stream:
        raw=stream.read(MAX_JSON+1)
    if len(raw)>MAX_JSON:
        raise ValueError("Evidence document exceeds bound")
    return raw,json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique_object,
                          parse_constant=reject_constant)

def exact_fields(obj,fields):
    if type(obj) is not dict or set(obj)!=set(fields):
        raise ValueError("Unexpected receipt fields")

def require(condition,reason):
    if not condition:
        raise ValueError(reason)

def compare_count(actual,expected):
    return type(actual) is int and actual==expected

def verify(receipt_path,manifest_path,expected_blob_sha256):
    require(isinstance(expected_blob_sha256,str) and
            re.fullmatch(r"[0-9a-fA-F]{64}",expected_blob_sha256) is not None,
            "Invalid independent blob pin")
    require(receipt_path.suffix.lower()==".json","Only completed JSON receipts accepted")
    raw,receipt=load_document(receipt_path)
    manifest_raw,manifest=load_document(manifest_path)
    expected,_=manifest_inventory(manifest)
    count=len(expected)
    total=sum(row["size"] for row in expected.values())
    exact_fields(receipt,("status","manifest_sha256","blob","tree","runtime_integration",
                          "install_admission","distribution_admission"))
    require(receipt["status"]=="PORTABLE_JOINT_AUDIT_PASS_NOT_ADMITTED","Unexpected status")
    require(receipt["manifest_sha256"]==hashlib.sha256(manifest_raw).hexdigest(),
            "Manifest pin mismatch")
    require(receipt["runtime_integration"] is False,"Runtime integration claim not accepted")
    blob=receipt["blob"]
    tree=receipt["tree"]
    exact_fields(blob,("status","files","uncompressed_bytes","blob_sha256","entry_point",
                       "install_admission","distribution_admission"))
    exact_fields(tree,("status","files","bytes","install_admission","distribution_admission"))
    for obj in (receipt,blob,tree):
        require(obj["install_admission"] is False and obj["distribution_admission"] is False,
                "Admission flag must be false")
    require(blob["status"]=="PORTABLE_BLOB_AUDIT_PASS_NOT_ADMITTED","Unexpected blob status")
    require(tree["status"]=="PORTABLE_TREE_AUDIT_PASS_NOT_ADMITTED","Unexpected tree status")
    require(blob["blob_sha256"]==expected_blob_sha256.lower(),"Independent blob pin mismatch")
    require(blob["entry_point"]=="fasupport.exe","Entry point mismatch")
    require(compare_count(blob["files"],count) and compare_count(tree["files"],count),
            "File inventory count mismatch")
    require(compare_count(blob["uncompressed_bytes"],total) and compare_count(tree["bytes"],total),
            "Byte count mismatch")
    return {"status":"PORTABLE_RECEIPT_SCHEMA_AND_PINS_PASS_NOT_ADMITTED",
            "receipt_sha256":hashlib.sha256(raw).hexdigest(),
            "files":count,"bytes":total,"install_admission":False,
            "distribution_admission":False}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--expected-blob-sha256",required=True)
    args=parser.parse_args()
    print(json.dumps(verify(args.receipt,args.manifest,args.expected_blob_sha256),indent=2))
