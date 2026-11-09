#!/usr/bin/env python3
"""Produce a separate Zin V2 natural-direction elbow/knee viewer from the exact verified V1 base.
Preserves the complete original source ZIP, rigged GLB and V1 test. No walking/motion retargeting.
"""
from pathlib import Path
import hashlib
import json
import runpy

ROOT = Path("Character-Vault/Zin")
runpy.run_path("tools/zin_elbow_knee_viewer_builder.py", run_name="__main__")
base_path = ROOT / "Zin_Elbow_Knee_Test_V1.html"
v1 = base_path.read_text("utf8")
v1_hash = hashlib.sha256(v1.encode("utf8")).hexdigest()
expected_v1 = "ecf944413d57119b1977e7ef350871e48320a231b96094bf087391ba4f376ac9"
assert v1_hash == expected_v1, "V1 input changed unexpectedly; refuse to patch"

def replace_exact(a, b, count=1):
    global v1
    assert v1.count(a) == count, "Unexpected builder HTML template at "+repr(a[:80])
    v1 = v1.replace(a, b)

replace_exact("Zin · Genesis 8 Elbow & Knee Bend Test", "Zin · Genesis 8 Anatomical Elbow & Knee Test V2")
replace_exact("Actual preserved model · elbow & knee rig test · V1", "Original G8F · anatomical elbow/knee joint test · V2")
replace_exact("Joints", "Joints", 0) if False else None
replace_exact(
    "Drag model to rotate · pinch to zoom. Joint sliders are independent. Original Zin model stays unchanged.",
    "Drag to rotate · pinch to zoom. Elbows bend forward (−X); knees bend backward (+X). Four separate joints; no walking. Original model unchanged.",
)
# V1 shows signed raw rotations. The new positive 0..145 sliders report anatomically
# meaningful FLEXION angles. The model receives -X for BOTH original G8F forearms,
# +X for BOTH shins, exactly as established by the owner's Samsung screenshots.
replace_exact('min="-145" max="145"', 'min="0" max="145"', 4)
replace_exact(
    "if($('reverseRight').checked && id[0]==='r')a=-a;",
    "if(id[1]==='e')a=-a; // Zin verified: left and right elbow natural flexion is local NEGATIVE X.\n"
    "  if($('reverseRight').checked && id[0]==='r')a=-a; // diagnostics only.",
)
replace_exact("Mirror right-joint angle", "Reverse right bend (diagnostic)")
replace_exact(
    "setAngles({le:90,re:90})",
    "setAngles({le:90,re:90})",
    0,
) if False else None
replace_exact(
    "170-joint Zin rig loaded · ready",
    "Zin original rig · anatomical flex controls ready",
)
replace_exact(
    "Searching original Genesis 8 joints…",
    "Validating original Genesis 8 elbow and knee bones…",
)
# Add hard limits visible below the sliders to reduce confusion during QA.
replace_exact(
    '</div>\n<div class="axes"><label><input id="markers"',
    '</div>\n<div class="note">Flexion range: 0° straight → 145° bent. Both elbows use −X; both knees use +X. The alternate axis and right-side reverse switch are diagnostic only.</div>\n<div class="axes"><label><input id="markers"',
)
assert 'if(id[1]===\'e\')a=-a;' in v1
assert v1.count('min="0" max="145"') == 4
assert v1.count('id="glbData"') == 1
out = ROOT / "Zin_Anatomical_Elbows_Knees_V2.html"
out.write_text(v1, encoding="utf8")
original_model = (ROOT / "Zin_G8F_Rigged_Model.glb").read_bytes()
assert hashlib.sha256(original_model).hexdigest() == "6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be"
qa = {
 "character":"Zin","version":"v2",
 "scope":"elbow and knee articulation ONLY; no walking changes",
 "model_source":"original intact private vaulted native Genesis8 170-joint GLB",
 "model_sha256":hashlib.sha256(original_model).hexdigest(),
 "source_zip_sha256":"3cb141287c304c3d3c291f4f1605b8367bb2a86a3e27c4335a859fd0f0571101",
 "from_viewer_v1_sha256":expected_v1,
 "elbow_bones":["lForeArm","rForeArm"],
 "knee_bones":["lShin","rShin"],
 "physical_flexion_degrees":[0,145],
 "local_elbow_axis":"-X both sides",
 "local_knee_axis":"+X both sides",
 "presets":{"elbows":90,"knees":70,"neutral":0},
 "preserve_original_model":True,"preserve_original_viewer":True,
 "viewer":str(out),"viewer_size":out.stat().st_size,
 "viewer_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
 "verification":"source hashes and joint control source validated; Android visual user approval pending"
}
(ROOT / "ZIN_ANATOMICAL_JOINTS_V2_QA.json").write_text(json.dumps(qa,indent=2)+"\n")
print(json.dumps(qa,indent=2))
