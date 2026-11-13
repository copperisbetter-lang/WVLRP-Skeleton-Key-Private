#!/usr/bin/env python3
"""Back up an ACTUAL saved Cecil 1 head fit checkpoint to the PRIVATE current GitHub branch.

This is not a Blender builder. It packs already-existing files into reconstructable
base64 fragments plus SHA256 manifest, and optionally commits/pushes them.
Never claim a GitHub backup unless the --publish remote SHA check succeeds.
"""
import argparse, base64, gzip, hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BACKUPS=ROOT/"Character-Vault"/"Cecil-1"/"head-fit-checkpoints"
def sha256(data): return hashlib.sha256(data).hexdigest()
def git(*args):
    p=subprocess.run(["git",*args],cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode: raise RuntimeError(f"git {' '.join(args)} failed: {p.stderr[-1200:]}")
    return p.stdout.strip()
def safe_name(s):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,70}",s):
        raise ValueError("Use only letters, digits, dash, dot, underscore for run/stage")
    return s
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",required=True,help="Unique ID such as 20261113-astrafit01")
    p.add_argument("--stage",required=True,help="Stage such as initial or joined")
    p.add_argument("--file",action="append",required=True,help="Existing .blend/.glb/.json file, repeat as needed")
    p.add_argument("--publish",action="store_true",help="Commit/push to private GitHub and check remote SHA")
    a=p.parse_args()
    branch=git("branch","--show-current")
    if not branch.startswith("feature/cecil-1-g9-clean-"):
        raise RuntimeError(f"STOP: wrong branch {branch!r}; do not save on main or a shared branch")
    destination=BACKUPS/safe_name(a.run)/safe_name(a.stage)
    destination.mkdir(parents=True,exist_ok=True)
    entries=[]
    for name in a.file:
        fp=Path(name)
        if not fp.is_absolute(): fp=ROOT/fp
        fp=fp.resolve()
        if not fp.is_relative_to(ROOT) or not fp.is_file():
            raise FileNotFoundError(f"Expected existing source file inside repo: {name}")
        data=fp.read_bytes()
        if not data: raise ValueError(f"Empty source: {fp}")
        packed=gzip.compress(data,compresslevel=4,mtime=0)
        encoded=base64.b64encode(packed).decode("ascii")
        step=1024*1024
        chunks=[encoded[i:i+step] for i in range(0,len(encoded),step)]
        for i,chunk in enumerate(chunks):
            part=destination/f"{fp.name}.gz.b64.part{i:03d}"
            if part.exists() and part.read_text()!=chunk:
                raise RuntimeError(f"Existing checkpoint part differs: {part}")
            part.write_text(chunk)
        entries.append(dict(filename=fp.name,source_repo_path=str(fp.relative_to(ROOT)),
                            bytes=len(data),sha256=sha256(data),gzip_bytes=len(packed),
                            gzip_sha256=sha256(packed),parts=len(chunks)))
    manifest=destination/"MANIFEST.json"
    content=json.dumps({"status":"recorded source outputs; owner visual approval not implied",
       "run":a.run,"stage":a.stage,"files":entries,
       "restore":"base64-decode ordered *.gz.b64.partXXX, gzip-decompress, verify SHA256"},indent=2)+"\n"
    if manifest.exists() and manifest.read_text()!=content:
        raise RuntimeError("Conflicting checkpoint manifest. Choose a new stage.")
    manifest.write_text(content)
    print("Local checkpoint prepared:",destination,"files",len(entries),flush=True)
    if not a.publish:
        print("NOT REMOTE SAVED. Re-run with --publish for GitHub durability.",flush=True)
        return 0
    git("add","--",str(destination.relative_to(ROOT)))
    try: git("commit","-m",f"Dad G9 Astra checkpoint {a.run} {a.stage}")
    except RuntimeError:
        if not git("status","--porcelain","--",str(destination.relative_to(ROOT))):
            print("Checkpoint already committed locally; checking remote.")
        else: raise
    git("push","origin",f"HEAD:refs/heads/{branch}")
    local=git("rev-parse","HEAD")
    remote=git("ls-remote","--heads","origin",branch).split()
    if len(remote)<2 or remote[0]!=local:
        raise RuntimeError("GitHub readback mismatch: NOT verified remotely")
    print("VERIFIED PRIVATE GITHUB BACKUP:",local,"path",destination.relative_to(ROOT))
    return 0
if __name__=="__main__":
    try: sys.exit(main())
    except Exception as e: print("BACKUP FAILED / NOT CONFIRMED:",e,file=sys.stderr);sys.exit(1)
