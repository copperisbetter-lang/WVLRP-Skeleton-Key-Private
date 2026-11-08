#!/usr/bin/env python3
"""Diagnostic only: locate visible scalp/neck dark seam polygons in saved V5 mesh."""
import bpy,json,pathlib,datetime,math
from mathutils import Vector
p=pathlib.Path('Character-Vault/Genesis8-NewGirl/V5')
bpy.ops.wm.open_mainfile(filepath=str((p/'Genesis8_NewGirl_V5_EDITABLE.blend').resolve()),load_ui=False)
scene=bpy.context.scene
body=bpy.data.objects['WVLRP_NewGirl_V5_Genesis8Female']
uv_layer=body.data.uv_layers.active
assert uv_layer is not None
img=next(i for i in bpy.data.images if 'DIFFUSE_PADDED' in i.name)
w,h=img.size
if not(w==7168 and h==1024):raise ValueError('Missing correct atlas')
def nearest_rgb(u,v):
    u=max(0,min(0.999999,float(u)))
    v=max(0,min(0.999999,float(v)))
    ix=int(u*w);iy=int(v*h)
    k=(iy*w+ix)*4
    return [round(float(img.pixels[k+i]),3) for i in range(3)]
def ray(x,z):
    origin=Vector((x,-2.5,z))
    direction=Vector((0,1,0))
    hit,loc,normal,idx,obj,matrix=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,direction)
    if not hit:return {'point':[x,z],'hit':False}
    if obj!=body:return {'point':[x,z],'hit':True,'object':obj.name,'poly':idx}
    poly=body.data.polygons[idx]
    coords=[]
    for li in range(poly.loop_start,poly.loop_start+poly.loop_total):
        uv=uv_layer.data[li].uv
        vid=body.data.loops[li].vertex_index
        coords.append({'vertex':vid,'uv':[round(float(uv.x),6),round(float(uv.y),6)],'rgb':nearest_rgb(uv.x,uv.y)})
    center_uv=Vector((sum(c['uv'][0] for c in coords)/len(coords),sum(c['uv'][1] for c in coords)/len(coords)))
    return {'point':[x,z],'hit':True,'poly':idx,'material':body.material_slots[poly.material_index].material.name,
      'sample_location':[round(float(v),4) for v in loc],
      'sample_normal':[round(float(v),3) for v in normal],
      'polygon_corner_samples':coords,'mean_uv_rgb':nearest_rgb(*center_uv)}
points=[]
for z in [1.50,1.53,1.56,1.59,1.62]:
    for x in [-0.085,-0.07,-0.06,-0.055,0.055,0.06,0.07,0.085]:
        points.append(ray(x,z))
for z in [1.745,1.76,1.775,1.79,1.8]:
    for x in [-0.09,-0.05,-0.025,0,0.025,0.05,0.09]:
        points.append(ray(x,z))
for z in [1.42,1.46,1.49]:
    for x in [-0.24,-0.18,-0.13,0.13,0.18,0.24]:
        points.append(ray(x,z))
report={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'purpose':'Pinpoint material and UV values of dark neck / scalp / shoulder visible surface polygons',
'model':'Genesis8_NewGirl_V5_EDITABLE.blend','atlas_resolution':[w,h],
'ray_sample_count':len(points),'samples':points}
out=p/'SEAM_RAY_DIAGNOSTIC.json'
out.write_text(json.dumps(report,indent=2))
print('Wrote',out,'hit_count',sum(1 for q in points if q.get('hit')))
