"""Capture actual Stage3 Dad + G9 geometry for a clean parametric shirt (no edits)."""
import bpy,hashlib,json,statistics
from pathlib import Path
p=Path('/tmp/dad-measure-input/Dad_G9_Stage3_Lowered_18mm_Working.blend')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='fbb8c737c51309a273950ac85da6e31398057ef94e65273cba51b806548d9008'
bpy.ops.wm.open_mainfile(filepath=str(p))
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
def pct(a,q):
    if not a:return None
    a=sorted(a)
    return round(a[int((len(a)-1)*q)],5)
def slices(mesh,levels,eps=.025,limitx=.50):
    verts=[tuple(v.co) for v in mesh.data.vertices]
    ret=[]
    for z in levels:
        a=[(x,y) for x,y,vz in verts if abs(vz-z)<eps and abs(x)<limitx]
        b=[(x,y) for x,y in a if abs(x)<.3]
        ret.append(dict(z=z,n=len(a),central_n=len(b),
            xmin=pct([x for x,y in a],.03),xmax=pct([x for x,y in a],.97),
            ymin=pct([y for x,y in a],.03),ymax=pct([y for x,y in a],.97),
            central_ymin=pct([y for x,y in b],.03),central_ymax=pct([y for x,y in b],.97)))
    return ret
bones=[]
for b in rig.data.bones:
    if any(k in b.name.lower() for k in ('spine','neck','clav','shldr','shoulder','arm','chest','collar','abdomen','pelvis')):
        bones.append(dict(name=b.name,head=[round(float(x),5) for x in b.head_local],tail=[round(float(x),5) for x in b.tail_local]))
d={'body_slices':slices(body,[.87,.94,1.0,1.08,1.16,1.24,1.32,1.38,1.43,1.47,1.50,1.53],.018),
   'dad_scan_slices':slices(head,[1.46,1.48,1.50,1.52,1.54,1.57],.014),
   'rig_related_bones':bones,
   'body_bbox':[[min(v.co[i] for v in body.data.vertices),max(v.co[i] for v in body.data.vertices)] for i in range(3)],
   'scan_bbox':[[min(v.co[i] for v in head.data.vertices),max(v.co[i] for v in head.data.vertices)] for i in range(3)],
   'original_scan_unchanged':True}
out=Path('Character-Vault/Cecil-1/DAD_STAGE3_MEASURED_BODY_GEOMETRY.json')
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(d,indent=2))
print("REAL_DAD_G9_MEASUREMENTS_DONE",out,flush=True)
