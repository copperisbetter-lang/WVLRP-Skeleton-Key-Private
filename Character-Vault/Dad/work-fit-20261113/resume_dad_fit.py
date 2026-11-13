#!/usr/bin/env python3
"""Resume the interrupted Dad first-fit build without changing original sources.

Use --restore-only to reconstruct and verify the exact saved V7 body GLB.
The full fit REQUIRES the separately approved Dad head GLB and Blender.
V7 body proportions remain owner-REJECTED; this rebuild is a technical checkpoint,
NOT a final approved avatar.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "Character-Vault" / "Dad" / "fit-source"
STEPS = ROOT / "Character-Vault" / "Dad" / "work-fit-20261113"
WORK = ROOT / "work"
BODY_NAME = "Dad_G9_Male_Stout_Age73_Body_V7.glb"
BODY_SHA256 = "0458827512efc02669d85daab78e7c2b0110f26d2f5b802a9714e3e6080f6f1f"
HEAD_NAME = "0fb9d652-fffc-49c9-9bd1-fec04ad856f8.glb"
HEAD_SHA256 = "9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3"

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def restore_body():
    WORK.mkdir(exist_ok=True, parents=True)
    body = WORK / BODY_NAME
    if body.exists() and digest(body) == BODY_SHA256:
        print("Existing source body exact SHA256 verified:", body)
        return body
    manifest = json.loads((SOURCE / "source.json").read_text())
    if manifest["sha256"] != BODY_SHA256 or manifest["parts"] != 63:
        raise RuntimeError("Unexpected source manifest; refusing to guess original.")
    paths = [SOURCE / f"body.b64.part{i:03d}" for i in range(63)]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError("Source body parts missing: " + ", ".join(missing))
    data64 = "".join(p.read_text(encoding="ascii").strip() for p in paths)
    decoded = base64.b64decode(data64, validate=True)
    if hashlib.sha256(decoded).hexdigest() != BODY_SHA256:
        raise RuntimeError("Reassembled body checksum mismatch; output not saved.")
    temp = body.with_suffix(".glb.tmp")
    temp.write_bytes(decoded)
    temp.replace(body)
    print("Restored V7 BODY ONLY:", body, len(decoded), "bytes; SHA256 OK")
    print("WARNING: V7 body likeness was rejected by owner; never mark approved.")
    return body

def run_blender(blender, script):
    cmd = [blender, "--background", "--factory-startup", "--python", str(STEPS / script)]
    env = os.environ.copy()
    env["DAD_WORKSPACE"] = str(ROOT)
    print("Running", script, flush=True)
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--head", type=Path, help="Path to ORIGINAL approved Dad head GLB (not the old colored model)")
    p.add_argument("--blender", default="blender", help="Blender executable")
    p.add_argument("--restore-only", action="store_true", help="Recover verified V7 body source without trying head join")
    args = p.parse_args()
    restore_body()
    if args.restore_only:
        print("Recovery stage complete. Fit not run; no head/body composite built.")
        return 0
    original_head = args.head or (Path(os.environ["DAD_APPROVED_HEAD"]) if os.environ.get("DAD_APPROVED_HEAD") else None)
    if original_head is None or not original_head.is_file():
        print("BLOCKED: Exact original Dad head GLB not in this checkout. Supply --head /path/to/approved.glb.")
        print("Do not substitute the G9 placeholder or colored Dad face-test GLBs.")
        return 2
    if digest(original_head) != HEAD_SHA256:
        raise RuntimeError("HEAD SHA256 mismatch: refusing an unapproved replacement.")
    head_dest = ROOT / HEAD_NAME
    if not head_dest.exists():
        shutil.copy2(original_head, head_dest)
    if digest(head_dest) != HEAD_SHA256:
        raise RuntimeError("Existing head destination differs from approved original; refusing overwrite.")
    if not shutil.which(args.blender) and not Path(args.blender).is_file():
        print("BLOCKED: Blender executable missing. Verified body and head remain intact.")
        return 3
    # Existing scripts, rather than a new guessed mesh builder.
    for script in ("prepare_body_blend.py", "build_fit.py", "finish_fit.py", "test_fit.py"):
        run_blender(args.blender, script)
    output = WORK / "Dad_G9_Joined_Fit.glb"
    if not output.is_file():
        raise RuntimeError("Original fit scripts returned without the required joined GLB.")
    print("Recreated first-fit candidate:", output, "SHA256", digest(output))
    print("NOT owner-approved; V7 silhouette and neck/textures require visual QA.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
