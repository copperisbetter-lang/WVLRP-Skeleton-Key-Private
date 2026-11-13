#!/usr/bin/env python3
"""Run ONE saved Dad G9 build stage quickly, checkpoint/push BEFORE doing the next.

Works only in the dedicated PRIVATE feature/dad-g9-astra-ready-20261113 branch.
Uses the original recovered scripts unchanged. Blender preview renders are deferred
until the binary .blend/.glb model is safely saved to remote GitHub.
"""
import argparse, hashlib, os, shutil, subprocess, sys
from pathlib import Path
from resume_dad_fit import restore_body, digest, HEAD_NAME, HEAD_SHA256

ROOT=Path(__file__).resolve().parents[3]
STEPS=Path(__file__).resolve().parent
WORK=ROOT/"work"
RENDER_CALL="bpy.ops.render.render(write_still=True)"
def run_blender(script,blender):
    env=os.environ.copy()
    env["DAD_WORKSPACE"]=str(ROOT)
    subprocess.run([blender,"--background","--factory-startup","--python",str(script)],
                   cwd=ROOT,env=env,check=True)
def safe_renderless_copy(filename):
    src=STEPS/filename
    txt=src.read_text()
    if RENDER_CALL not in txt:
        raise RuntimeError(f"Render-only optimization cannot be applied safely to {filename}; stop")
    # No mesh, transform, joint, save, or export logic is changed.
    out=WORK/("fast_"+filename)
    out.write_text(txt.replace(RENDER_CALL, "print('FAST_MODE: deferred raster render until after GitHub checkpoint')"))
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage",required=True,choices=["prepare","initial","joined","motion"])
    p.add_argument("--run",required=True,help="Unique short run ID e.g. dad-20261113-01")
    p.add_argument("--head",type=Path,help="Approved untouched Dad head GLB for prepare stage")
    p.add_argument("--blender",default="blender")
    p.add_argument("--local-only",action="store_true",help="Unsafe as final backup; no GitHub push")
    a=p.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    if not shutil.which(a.blender) and not Path(a.blender).is_file():
        raise RuntimeError("Blender executable unavailable. Do not spend session pretending to build.")
    expected={
        "prepare":["work/body_original.blend"],
        "initial":["work/fit_initial.blend"],
        "joined":["work/Dad_G9_Joined_Fit.blend","work/Dad_G9_Joined_Fit.glb","work/fit_qa.json"],
        "motion":["work/motion_qa.json"],
    }
    if a.stage=="prepare":
        restore_body()
        head=a.head
        if not head or not head.is_file():
            raise RuntimeError("Approved original head GLB unavailable; do not use a lookalike.")
        if digest(head)!=HEAD_SHA256:
            raise RuntimeError("Original approved head SHA256 mismatch; stop.")
        dest=ROOT/HEAD_NAME
        if dest.exists() and digest(dest)!=HEAD_SHA256:
            raise RuntimeError("Head target already exists but isn't approved; stop.")
        if not dest.exists(): shutil.copy2(head,dest)
        script=STEPS/"prepare_body_blend.py"
    elif a.stage=="initial":
        if not (WORK/"body_original.blend").is_file():raise RuntimeError("Prepare stage not saved yet.")
        if not (ROOT/HEAD_NAME).is_file() or digest(ROOT/HEAD_NAME)!=HEAD_SHA256:
            raise RuntimeError("Approved head not staged; stop.")
        script=safe_renderless_copy("build_fit.py")
    elif a.stage=="joined":
        if not (WORK/"fit_initial.blend").is_file():raise RuntimeError("Initial stage absent.")
        script=safe_renderless_copy("finish_fit.py")
    else:
        if not (WORK/"Dad_G9_Joined_Fit.glb").is_file():raise RuntimeError("Joined GLB absent.")
        script=STEPS/"test_fit.py"
    print("RUNNING",a.stage,script,"(no slow renders in initial/joined)",flush=True)
    run_blender(script,a.blender)
    for rel in expected[a.stage]:
        f=ROOT/rel
        if not f.is_file() or f.stat().st_size==0:
            raise RuntimeError("Stage did not create "+rel)
        print("LOCAL OUTPUT:",rel,"bytes",f.stat().st_size,"SHA256",digest(f),flush=True)
    if a.local_only:
        print("WARNING: LOCAL ONLY; do not call this stage durably saved.",flush=True)
        return
    cmd=[sys.executable,str(STEPS/"checkpoint_dad_outputs.py"),
         "--run",a.run,"--stage",a.stage,"--publish"]
    for f in expected[a.stage]:cmd+=["--file",f]
    subprocess.run(cmd,cwd=ROOT,check=True)
    print("Remote checkpoint readback verified for stage",a.stage,flush=True)
if __name__=="__main__":
    try:main()
    except Exception as e:print("STOP: failed stage / NO UNVERIFIED SUCCESS:",e,file=sys.stderr);sys.exit(1)
