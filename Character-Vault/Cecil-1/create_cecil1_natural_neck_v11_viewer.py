#!/usr/bin/env python3
"""Build an OFFLINE, touch-rotatable 3D viewer around EXACT verified Cecil1+Dad GLB.

The viewer reuses the owner's previously proven offline 3D viewer runtime.
Only the HTML title/header/model data change. The approved head, Cecil body,
rig and mesh never change. Requires Python 3 standard library only.
"""
from pathlib import Path
import base64
import hashlib
import json
import re
import sys

SRC = Path("/tmp/cecil-viewer-input")
DEST = Path("/tmp/cecil-viewer-output")
MODEL = SRC / "Cecil1_Dad_TaperedNaturalNeck_V11.glb"
TEMPLATE = SRC / "Cecil_1_Genesis9_Clean_Male_ChromeViewer.html"
EXPECTED_MODEL = "830146302e589d99f046d377248cab93e5d5d72db0082dcf50f060f83c14d324"
EXPECTED_TEMPLATE = "4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8"
NAME = "Cecil1_Dad_NaturalNeck_V11_Rotate_3D.html"
PATTERN = r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    model = MODEL.read_bytes()
    orig_html_bytes = TEMPLATE.read_bytes()
    assert digest(model) == EXPECTED_MODEL, "Head-attached GLB is not the verified latest!"
    assert len(model) == 14188788, "Unexpected model byte size"
    assert model[:4] == b"glTF", "Not a GLB"
    assert digest(orig_html_bytes) == EXPECTED_TEMPLATE, "Unrecognized offline viewer source"
    html = orig_html_bytes.decode("utf-8")
    match = re.search(PATTERN, html, flags=re.S)
    assert match, "Offline viewer's embedded binary GLB script not found"
    replacement = base64.b64encode(model).decode("ascii")
    html = html[:match.start(2)] + replacement + html[match.end(2):]
    html, title_count = re.subn(
        r"<title>.*?</title>",
        "<title>Cecil 1 + Dad — V11 Tapered Natural Neck Fit 3D</title>",
        html, count=1, flags=re.I | re.S)
    assert title_count == 1
    html, heading_count = re.subn(
        r"<h1(?:\s[^>]*)?>.*?</h1>",
        "<h1>CECIL 1 + DAD — V11 TAPERED NATURAL NECK</h1>",
        html, count=1, flags=re.I | re.S)
    assert heading_count == 1
    # This is a visual-review model, NOT proof of owner approval or final age-73 shaping.
    # Display a minimal static overlay without preventing camera/touch gestures.
    overlay = '''
<style>
#cecil-headfit-review {
 position: fixed; z-index: 120; left: 9px; bottom: 9px;
 max-width: min(420px, calc(100vw - 18px)); color: #fff;
 background: rgba(5, 12, 22, .84); border: 1px solid #667b8c;
 border-radius: 10px; padding: 8px 12px;
 font: 12px/1.4 system-ui, Arial, sans-serif;
 pointer-events: none; user-select: none;
}
#cecil-headfit-review strong { color: #dcf5fb; }
</style>
<div id="cecil-headfit-review">
  <strong>Cecil 1 + Dad — actual saved 3D model</strong>
  <div>Drag to rotate · pinch or scroll to zoom · two fingers to pan</div>
  <div>V11 review candidate: original face and beard unchanged; lower neck taper removed giant shoulder flaps. Some seam and skin tone still pending. Not owner-approved.</div>
</div>
'''
    if "</body>" not in html.lower():
        raise ValueError("Template lacks HTML body terminator")
    at = html.lower().rfind("</body>")
    html = html[:at] + overlay + html[at:]
    # Unchanged model payload must roundtrip *inside the final HTML*.
    check = re.search(PATTERN, html, flags=re.S)
    assert check and base64.b64decode("".join(check.group(2).split()),validate=True) == model
    assert html.count('id="glbData"') == 1
    DEST.mkdir(exist_ok=True, parents=True)
    out = DEST / NAME
    out.write_text(html, encoding="utf-8")
    qa = {
        "model": "Cecil1_Dad_TaperedNaturalNeck_V11.glb",
        "source_model_release": "cecil1-tapered-original-neck-v11-43542228794",
        "source_body_viewer_release": "cecil-1-genesis9-clean-masculine-20261113",
        "glb_sha256": digest(model),
        "glb_bytes": len(model),
        "embedded_glb_exact": True,
        "viewer_sha256": digest(out.read_bytes()),
        "viewer_bytes": out.stat().st_size,
        "model_geometry_changed": False,
        "head_fit_owner_approved": False,
        "intent": "Interactive 3D orientation/neck fit review on Samsung/Chrome",
        "interactive_webgl_test_passed": False,
    }
    (DEST / "Cecil1_Dad_NaturalNeck_V11_3D_QA.json").write_text(json.dumps(qa, indent=2),encoding="utf-8")
    print("CECIL_HEAD_FIT_INTERACTIVE_HTML_WRITTEN", qa, flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("CECIL_VIEWER_FAILED", error, file=sys.stderr, flush=True)
        raise
