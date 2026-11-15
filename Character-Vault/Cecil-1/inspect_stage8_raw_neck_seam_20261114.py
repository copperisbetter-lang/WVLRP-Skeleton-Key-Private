"""READ-ONLY forensic mesh inspection of unshirted approved Dad Stage3 (lowered 18mm).
No seam geometry edits; preserve original .blend and scans as hashes. Diagnose open
edges and candidate safe trim planes before choosing whether to bridge and stitch.
"""
import bpy,bmesh,hashlib,json,math,statistics
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC=Path('/tmp/dad-seam8-in/Dad_G9_Stage3_Lowered_18mm_Working.blend')
OUT=Path('Character-Vault/Cecil-1/stage8-raw-seam-diagnostics')
OUT.mkdir(parents=True,exist_ok=True)
SHA='fbb8c737c51309a273950ac85da6e31398057ef94e65273cba51b806548d9008'
assert SRC.is_file() and hashlib.sha256(SRC.read_bytes()).hexdigest()==SHA
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scan=next(o for o in bpy.data.objects if o.type=='MESH' and 'Dad_Original_Head' in o.name)
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'G9_Cecil1_BODY_below' in o.name)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(scan.data.vertices)==16298 and len(rig.data.bones)==138
def sumstats(arr):
 if not arr:return None
 arr=sorted(arr)
 def at(q):return round(float(arr[int((len(arr)-1)*q)]),6)
 return {'count':len(arr),'min':at(0),'q01':at(.01),'q10':at(.1),
 'q50':at(.5),'q90':at(.9),'q99':at(.99),'max':at(1)}
def geom_stats(o):
 vs=o.data.vertices; lo=[[float(min(v.co[j] for v in vs)),float(max(v.co[j] for v in vs))] for j in range(3)]
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table()
 bound=[e for e in bm.edges if e.is_boundary]
 nonman=[e for e in bm.edges if not e.is_manifold and not e.is_boundary]
 adj={}
 for e in bound:
  a,b=[v.index for v in e.verts]
  adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
 seen=set();components=[]
 for seed in adj:
  if seed in seen:continue
  stack=[seed];seen.add(seed);comp=[]
  while stack:
   v=stack.pop();comp.append(v)
   for w in adj[v]:
    if w not in seen:seen.add(w);stack.append(w)
  coords=[tuple(bm.verts[i].co) for i in comp]
  components.append({'vertices':len(comp),'min_z':round(min(p[2] for p in coords),6),
   'max_z':round(max(p[2] for p in coords),6),
   'min_x':round(min(p[0] for p in coords),6),'max_x':round(max(p[0] for p in coords),6),
   'min_y':round(min(p[1] for p in coords),6),'max_y':round(max(p[1] for p in coords),6),
   'center_xyz':[round(sum(p[i] for p in coords)/len(coords),6) for i in range(3)]})
 bm.free()
 return {'name':o.name,'verts':len(vs),'faces':len(o.data.polygons),
  'bounds_xyz':lo,'transform':[list(row) for row in o.matrix_world],
  'open_boundary_edge_count':len(bound),'nonmanifold_edge_count':len(nonman),
  'boundary_components':sorted(components,key=lambda x:-x['vertices'])[:30],
  'armature_modifiers':[m.object.name if m.object else None for m in o.modifiers if m.type=='ARMATURE'],
  'vertex_groups':len(o.vertex_groups),'materials':[m.name if m else '' for m in o.data.materials]}
def slice_at(o,z,eps=.006):
 a=[v.co for v in o.data.vertices if abs(v.co.z-z)<=eps]
 return {'z':z,'n':len(a),'x':sumstats([p.x for p in a]),
         'y':sumstats([p.y for p in a])}
# Actual cutoff band surfaces; 6mm layers in lower neck for forensic pattern.
bands=[round(1.47+i*.01,3) for i in range(19)]
d={'source':str(SRC),'sha256':SHA,'original_rig_bones':len(rig.data.bones),
   'scan':geom_stats(scan),'g9_body':geom_stats(body),
   'scan_lower_neck_z_slices':[slice_at(scan,z) for z in bands],
   'body_upper_neck_z_slices':[slice_at(body,z) for z in bands],
   'protected_geometry_untouched':True,
   'source_shirt':False}
# Cross-object proximity: report true average geometric separation near neck.
# Nearest surface may be near an internal old patch, so not a substitute for QA.
bm=bmesh.new();bm.from_mesh(body.data);bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
bvh=BVHTree.FromBMesh(bm)
samples=[]
for v in scan.data.vertices:
 p=v.co
 if 1.475<=p.z<=1.57:
  hit,no,idx,dist=bvh.find_nearest(p)
  if hit is not None:samples.append((p.z,float(dist),p.y,p.x))
bm.free()
d['scan_to_G9_distances_by_height']=[
 {'zmin':low,'zmax':low+.02,'surface_nearest_distance_m':sumstats([q[1] for q in samples if low<=q[0]<low+.02])}
 for low in [1.47,1.49,1.51,1.53,1.55]]
# Count how many protected original scan triangles would be touched by
# a geometric cut near 1.50/1.52/1.54, so no accidental hidden face loss.
for cutoff in [1.49,1.50,1.51,1.52,1.53,1.54,1.55]:
 below=[v.index for v in scan.data.vertices if v.co.z<cutoff]
 tri=[p for p in scan.data.polygons if any(scan.data.vertices[i].co.z<cutoff for i in p.vertices)]
 d.setdefault('candidate_safe_cut_counts',[]).append(
 {'z':cutoff,'verts_below':len(below),'polygons_intersecting_or_below':len(tri)})
p=OUT/'DAD_STAGE8_RAW_SEAM_SCAN_AND_BODY_TOPOLOGY.json'
p.write_text(json.dumps(d,indent=2))
print('DAD_STAGE8_RAW_SEAM_DIAGNOSTICS_DONE',str(p),flush=True)
print('SCAN_BOUNDARIES',d['scan']['boundary_components'][:12],flush=True)
print('BODY_BOUNDARIES',d['g9_body']['boundary_components'][:12],flush=True)
print('SCAN_TO_BODY',d['scan_to_G9_distances_by_height'],flush=True)
