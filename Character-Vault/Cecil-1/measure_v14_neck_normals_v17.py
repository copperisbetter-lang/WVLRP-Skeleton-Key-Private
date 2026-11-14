"""Quantitative V17 normals audit of actual V14 scanned/bridge/body neck.
Read-only: helps decide whether Blender red backfaces indicate a genuine
inverted winding region or inner mesh showing through. No mesh edits.
"""
import bpy,bmesh,collections,json,math
from pathlib import Path
source=Path('/tmp/cecil17/Cecil1_Dad_LocalScanPatches_V14.blend')
out=Path('/tmp/cecil17/NECK_NORMAL_DIRECTION_REPORT.json')
bpy.ops.wm.open_mainfile(filepath=str(source))
mesh=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.polygons))
bm=bmesh.new();bm.from_mesh(mesh.data);bm.normal_update()
bridgefaces=[f for f in bm.faces if f.material_index==8]
assert len(bridgefaces)>100
zmin=min(v.co.z for f in bridgefaces for v in f.verts)
bridge_ring=[v for v in bm.verts if abs(v.co.z-zmin)<0.00002 and any(f.material_index==8 for f in v.link_faces)]
center=(sum(v.co.x for v in bridge_ring)/len(bridge_ring),sum(v.co.y for v in bridge_ring)/len(bridge_ring))
categories={}
z_bins=[(1.45,1.525),(1.525,1.539),(1.539,1.565),(1.565,1.600),(1.60,1.64),(1.64,1.70),(1.70,1.80)]
for mat in (6,7,8):
 for zlo,zhi in z_bins:
  for area in ('front','side','back'):
   counts=collections.Counter()
   normals=[]
   for f in bm.faces:
    if f.material_index!=mat:continue
    co=f.calc_center_median();z=float(co.z)
    if not zlo<=z<zhi:continue
    relative_y=co.y-center[1]
    region='front' if relative_y<-.022 else 'back' if relative_y>.022 else 'side'
    if region!=area:continue
    dx=co.x-center[0];dy=co.y-center[1]
    radius=math.hypot(dx,dy)
    if radius<.001:continue
    angle=float((f.normal.x*dx+f.normal.y*dy)/radius)
    normals.append(angle)
    counts['outward' if angle>.18 else 'inward' if angle<-.18 else 'tangent']+=1
   n=sum(counts.values())
   if not n:continue
   categories[f'material{mat}_z{zlo:.3f}-{zhi:.3f}_{area}']=dict(
    faces=n,inward=counts['inward'],outward=counts['outward'],tangent=counts['tangent'],
    inward_pct=round(counts['inward']/n*100,1),mean_radial_normal=round(sum(normals)/len(normals),4))
head_material=mesh.data.materials[7].name
report=dict(status='READ ONLY',geometry_modified=False,
  native_neck_cut_z=float(zmin),native_ring_center=[float(x) for x in center],
  material_names={str(m):mesh.data.materials[m].name for m in (6,7,8)},
  source_scan_head_material=head_material,
  bmesh_all_vertices=len(bm.verts),all_faces=len(bm.faces),
  normals_by_original_material_region=categories,
  important='If scan neck surface is inward-facing but facial scan is outward, isolate neck orientation only; avoid global face reversal.')
out.write_text(json.dumps(report,indent=2))
print('V17_ACTUAL_NORMAL_AUDIT',json.dumps(report),flush=True)
bm.free()
