#!/usr/bin/env python3
"""Restore a PRIVATE committed Dad checkpoint from base64/gzip parts, verifying SHA256."""
import argparse, base64, gzip, hashlib, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"Character-Vault"/"Cecil-1"/"head-fit-checkpoints"
def safe(s):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,70}",s): raise ValueError("Invalid checkpoint name")
    return s
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",required=True)
    p.add_argument("--stage",required=True,choices=["source","initial","joined","motion"])
    a=p.parse_args()
    root=BASE/safe(a.run)/safe(a.stage)
    manifest=json.loads((root/"MANIFEST.json").read_text())
    if manifest["run"]!=a.run or manifest["stage"]!=a.stage:raise RuntimeError("Manifest stage mismatch")
    for entry in manifest["files"]:
        name=entry["filename"]
        pieces=[(root/f"{name}.gz.b64.part{i:03d}").read_text() for i in range(entry["parts"])]
        gz=base64.b64decode("".join(pieces),validate=True)
        if sha(gz)!=entry["gzip_sha256"]: raise RuntimeError("Gzip checksum failed: "+name)
        data=gzip.decompress(gz)
        if sha(data)!=entry["sha256"] or len(data)!=entry["bytes"]:raise RuntimeError("Source checksum failed: "+name)
        dest=(ROOT/entry["source_repo_path"]).resolve()
        if not dest.is_relative_to(ROOT):raise RuntimeError("Unsafe output path")
        dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists() and dest.read_bytes()!=data:raise RuntimeError("Refusing to overwrite different file: "+str(dest))
        dest.write_bytes(data)
        print("VERIFIED restored:",entry["source_repo_path"],entry["sha256"])
if __name__=="__main__":
    try:main()
    except Exception as e:print("RESTORE FAILED:",e,file=sys.stderr);sys.exit(1)
