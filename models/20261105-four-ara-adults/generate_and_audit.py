#!/usr/bin/env python3
"""Run OFFICIAL Ara 3D Gen CLI; never create or modify garments outside its wardrobe.
Private development exports only. No public display of undressed technical body meshes.
"""
import hashlib
import json
import math
import os
import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path("/tmp/ara3dgen")
PROFILES = ROOT / "params"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
MANIFEST = json.loads((ROOT / "CHARACTER_MANIFEST.json").read_text())
SOURCE_SHA = MANIFEST["upstream_sha"]
TARGET_CM = 100 * MANIFEST["target_female_height_m"]

PROFILE_NAMES = [
    "Ara_Female18_CropMini_PENDING",
    "Ara_Female18_Neutral",
    "Ara_Male23_KhakiTee",
    "Ara_Male24_SwimTrunks_PENDING",
]
profiles = {
    name: json.loads((PROFILES / (name + ".params.json")).read_text())
    for name in PROFILE_NAMES
}
female_a, female_b = PROFILE_NAMES[:2]
body_keys = set(profiles[female_a]) - {"name", "outfit", "top", "jacket",
                                      "bottom", "underwear", "shoes",
                                      "garmentStyles", "accessories", "hat"}
assert {k: profiles[female_a][k] for k in body_keys} == {
    k: profiles[female_b][k] for k in body_keys
}, "The two women must be identical except their site-original clothing state"
assert profiles[female_a]["age"] == profiles[female_b]["age"] == 0.34375
assert profiles[female_a]["gender"] == profiles[female_b]["gender"] == 0
assert profiles[female_a]["seed"] == profiles[female_b]["seed"]
assert profiles["Ara_Male23_KhakiTee"]["top"] == "oversized_tee"
assert profiles["Ara_Male23_KhakiTee"]["bottom"] == "cargo_shorts"
assert profiles["Ara_Male24_SwimTrunks_PENDING"]["top"] == "none"
assert profiles["Ara_Male24_SwimTrunks_PENDING"]["bottom"] == "none"

def verify_original_wardrobe():
    root = SOURCE / "src" / "core" / "garments"
    catalog = "\n".join(p.read_text() for p in root.glob("*.ts"))
    for id_ in ("oversized_tee", "cargo_shorts"):
        assert re.search(r"\bid:\s*['\"]" + re.escape(id_) + r"['\"]", catalog), id_
    print("SITE SOURCE GARMENTS VERIFIED: oversized_tee / cargo_shorts", flush=True)
    # Absent exact outfits are explicit blockers; do not make substitutes.
    for missing in ("mini_skirt", "crop_top", "swim_trunks"):
        if re.search(r"\bid:\s*['\"]" + missing + r"['\"]", catalog):
            print("INFO source added wardrobe ID, review catalog before dressing:", missing, flush=True)

def export(params, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".params.json", delete=False) as fh:
        temp = Path(fh.name)
        json.dump(params, fh)
    try:
        command = [
            "npm", "run", "export", "--",
            "--params", str(temp), "--detail", "medium",
            "--formats", "glb", "--out", str(out_dir)
        ]
        result = subprocess.run(command, cwd=SOURCE, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=800, check=False)
        print(result.stdout[-12000:], flush=True)
        if result.returncode:
            raise RuntimeError(f"Ara export failed for {params['name']}: {result.returncode}")
        # The Ara export CLI reports body height in cm.
        match = re.search(re.escape(params["name"]) + r":\s*([0-9]+)\s*cm", result.stdout)
        if not match:
            raise RuntimeError("Official Ara did not report height for " + params["name"])
        result_file = out_dir / (params["name"] + ".glb")
        if not result_file.is_file():
            actual = list(out_dir.glob("*.glb"))
            raise RuntimeError("Expected GLB not exported: " + str(result_file) + "; found " + str(actual))
        return int(match.group(1)), result_file
    finally:
        temp.unlink(missing_ok=True)

def calibrate_height():
    probe_dir = Path("/tmp/wvlrp-ara-height-probes")
    input_ = profiles[female_b]
    samples = []
    for h in (0.25, 0.75):
        probe = dict(input_, name=f"Ara_HgtProbe_{int(h*100)}", height=h,
                     animations=False, faceShapes=False, speechShapes=False)
        cm, path = export(probe, probe_dir)
        print("HEIGHT PROBE", h, cm, flush=True)
        samples.append((h, cm))
        path.unlink(missing_ok=True)
    for attempt in range(5):
        (ha, ca), (hb, cb) = samples[-2:]
        if abs(cb-ca) < 1:
            raise RuntimeError("Cannot calibrate Ara height: body height did not respond")
        h = min(1.0, max(0.0, ha + (TARGET_CM-ca) * (hb-ha) / (cb-ca)))
        probe = dict(input_, name=f"Ara_HgtFit_{attempt}", height=h,
                     animations=False, faceShapes=False, speechShapes=False)
        cm, path = export(probe, probe_dir)
        path.unlink(missing_ok=True)
        samples.append((h, cm))
        print("HEIGHT FIT", h, cm, "target", TARGET_CM, flush=True)
        if abs(cm - TARGET_CM) <= 1.5:
            return h, cm, samples
    raise RuntimeError("Could not fit female height within 1.5cm from 5 ft 4 in; no exports committed")

def glb_info(file: Path):
    with open(file, "rb") as fh:
        data = fh.read()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("Not a binary glTF model: " + str(file))
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2 or total != len(data):
        raise ValueError("Corrupted GLB header: " + str(file))
    length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A:
        raise ValueError("First GLB chunk must be JSON")
    doc = json.loads(data[20:20 + length])
    names = [m.get("name", "") for m in doc.get("materials", [])]
    skins = doc.get("skins", [])
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "meshes": len(doc.get("meshes", [])),
        "skins": len(skins),
        "joints": [len(sk.get("joints", [])) for sk in skins],
        "animations": len(doc.get("animations", [])),
        "animation_names": [a.get("name", "") for a in doc.get("animations", [])],
        "materials": names,
    }

def main():
    verify_original_wardrobe()
    h, cm_fit, samples = calibrate_height()
    for name in (female_a, female_b):
        profiles[name]["height"] = h
    qa = {
        "source": "OFFICIAL ARA website engine / GitHub source",
        "site": MANIFEST["original_site"],
        "upstream_sha": SOURCE_SHA,
        "state": "working draft; no owner visual approval",
        "target_female_height_cm": TARGET_CM,
        "calibrated_female_height": h,
        "height_probe_samples": samples,
        "native_wardrobe_missing": MANIFEST["source_garment_ids_missing"],
        "wardrobe_blockers": {
            female_a: "Mini skirt + navel-baring crop shirt absent from source; exported PRIVATE neutral/underwear-only placeholder, not a completed dressed model",
            "Ara_Male24_SwimTrunks_PENDING": "Men's swim trunks absent; exported PRIVATE underwear-only base, not swim trunks"
        },
        "outputs": {}
    }
    for name in PROFILE_NAMES:
        params = profiles[name]
        # Store as effective source parameters so this exact figure can be rebuilt.
        (OUT / (name + ".effective.params.json")).write_text(json.dumps(params, indent=2) + "\n")
        actual_cm, file = export(params, OUT)
        inv = glb_info(file)
        assert inv["skins"] >= 1 and max(inv["joints"] or [0]) >= 60, name
        assert inv["animations"] >= 60, (name, inv["animations"])
        if name.startswith("Ara_Female18"):
            assert abs(actual_cm-TARGET_CM)<=1.5, (name, actual_cm, TARGET_CM)
        if name=="Ara_Male23_KhakiTee":
            material_words=" ".join(inv["materials"]).lower()
            assert "cargo short" in material_words, "Original Ara cargo shorts not detected"
            assert ("tee" in material_words or "shirt" in material_words), "Original Ara tee not detected"
        qa["outputs"][name] = {
            **inv, "generated_height_cm": actual_cm,
            "age_years": 18 if name.startswith("Ara_Female18") else (23 if "Male23" in name else 24),
            "completed_wardrobe": name in (female_b, "Ara_Male23_KhakiTee")
        }
        print("VERIFIED MODEL", name, actual_cm, inv["bytes"], inv["animations"], flush=True)
    assert profiles[female_a]["seed"] == profiles[female_b]["seed"], "Female identities diverged"
    (OUT/"NATIVE_CHARACTER_QA.json").write_text(json.dumps(qa, indent=2)+"\n")
    print("WVLRP_ARA_4_PRIVATE_GLBS_QA_PASS", json.dumps({
        n: {k: qa["outputs"][n][k] for k in ("generated_height_cm", "skins", "animations", "bytes")}
        for n in PROFILE_NAMES
    }), flush=True)

if __name__=="__main__":
    main()
