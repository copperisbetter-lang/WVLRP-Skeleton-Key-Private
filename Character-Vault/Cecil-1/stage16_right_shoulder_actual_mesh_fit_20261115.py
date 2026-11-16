"""Stage16: measured, tightly localized RIGHT-shoulder original Dad scan -> G9 alignment.
The user's phone close-up shows Dad's own right scan shoulder sits slightly BELOW
native G9 body surface. Do not apply mere texture-opacity feathering as a substitute.
This script raises/backs out a few millimeters ONLY the low posterior right scan
overlap, toward genuine native G9 donor surface. Stage15/originals remain immutable.
This is a clinical fit TRIAL, NOT a watertight weld or finished color seam.
"""
from pathlib import Path
import base64,collections,hashlib,json,math,re,statistics,struct
ROOT=Path('/tmp/dad16-input')
OUT=Path('/tmp/dad16-out'); OUT.mkdir(parents=True,exist_ok=True)
INPUT=ROOT/'Dad_Stage15_Natural_Nape_Contour_Bare.glb'
TEMPLATE=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
IN_SHA='f0027eb8823118819df5cb603435f08ff525e760f518d4bedb9622d6785b26ce'
T_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
sha=lambda b:hashlib.sha256(b).hexdigest()
src=INPUT.read_bytes()
assert sha(src)==IN_SHA and src[:4]==b'glTF'
n=struct.unpack_from('<I',src,12)[0]
g=json.loads(src[20:20+n]); off=20+n+8
assert src[off-4:off]==b'BIN\x00'
data=bytearray(src[off:])
assert len(g['skins'])>=1 and len(g['skins'][0]['joints'])==138
assert len(g['meshes'])==2 and g['nodes'][138]['mesh']==0 and g['nodes'][139]['mesh']==1
scan=g['meshes'][0]['primitives'][0]
body_json=json.dumps(g['meshes'][1],sort_keys=True)
oldattrs=dict(scan['attributes'])
fmtmap={5121:('B',1),5123:('H',2),5125:('I',4),5126:('f',4)}
compmap={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(idx):
    a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
    fmt,unit=fmtmap[a['componentType']];nn=compmap[a['type']]
    base=v.get('byteOffset',0)+a.get('byteOffset',0)
    stride=v.get('byteStride',unit*nn)
    return [struct.unpack_from('<'+fmt*nn,data,base+i*stride) for i in range(a['count'])]
pos=read(scan['attributes']['POSITION']); assert len(pos)==16300
indices=[v[0] for v in read(scan['indices'])]
assert len(indices)%3==0
bone_nodes=g['skins'][0]['joints']
def boneworldx(i):
    # Determine Dad's own RIGHT side from native DAZ joint offsets,
    # not by assuming camera/mirrored screenshot orientation.
    a=g['nodes'][i]; x=a.get('translation',[0,0,0])[0]
    return float(x)
right_candidates=[]
for i in bone_nodes:
    name=g['nodes'][i].get('name','')
    if any(k in name.lower() for k in ('rcollar','rshldr','rshoulder','rightcollar','rightshoulder','r_shoulder','r_collar')):
        right_candidates.append((name,boneworldx(i)))
assert right_candidates, 'Cannot determine DAZ character-right side from bones'
right_vals=[x for _,x in right_candidates if abs(x)>0.005]
assert right_vals,('No measured nonzero native G9 right-side joint offsets',right_candidates)
right_sign=1 if statistics.median(right_vals)>0 else -1
assert all(x*right_sign>0 for x in right_vals),right_candidates
print('ACTUAL_DAZ_G9_CHARACTER_RIGHT_SIDE',right_candidates,right_sign,flush=True)

def smooth(lo,hi,t):
    z=max(0.,min(1.,(t-lo)/(hi-lo)))
    return z*z*(3.-2.*z)
# Sample the unmodified native Genesis 9 torso around natural neck/shoulders.
right_body=[]
for prim in g['meshes'][1]['primitives']:
    if 'POSITION' not in prim['attributes']: continue
    for q in read(prim['attributes']['POSITION']):
        x,y,z=q
        if right_sign*x>0.035 and right_sign*x<0.27 and 1.425<y<1.61 and -0.22<z<0.055:
            right_body.append(q)
assert len(right_body)>100,('No real body donor found',len(right_body))
CELL=.012
grid=collections.defaultdict(list)
def key(p):return tuple(math.floor(float(v)/CELL) for v in p)
for q in right_body:grid[key(q)].append(q)
def closest(p):
    a=key(p);best=None;d2min=.042**2
    for dx in range(-4,5):
        for dy in range(-4,5):
            for dz in range(-4,5):
                for q in grid.get((a[0]+dx,a[1]+dy,a[2]+dz),()):
                    d2=sum((p[j]-q[j])**2 for j in range(3))
                    if d2<d2min:
                        best=q;d2min=d2
    return best,math.sqrt(d2min)
newpos=[];moved=[];matched=0;positive_gaps=[]
for p in pos:
    x,y,z=map(float,p)
    side=right_sign*x
    # Lower scan mesh on back of Dad's own right neck/shoulder only.
    region=smooth(.042,.085,side)*(1-smooth(.132,.186,side))
    region*=smooth(.01,.075,-z)*(1-smooth(1.505,1.58,y))
    if region<=.002:
        newpos.append(p);continue
    q,d=closest((x,y,z))
    if q is None or d>.038:
        newpos.append(p);continue
    matched+=1
    # Positive delta_y proves scan is LOWER than the adjacent native body
    # surface in actual G9 geometry (as user observed). Avoid arbitrary raising.
    up=max(0.,min(.010,float(q[1])-y+.001))
    # If the scan dips INSIDE the back skin, also nudge it to native back depth.
    rear=max(0.,min(.007,z-float(q[2])+.0004))
    factor=region*(1-smooth(.022,.038,d))
    if up>.001:positive_gaps.append(up)
    dy=min(.009,up*factor)
    dz=-min(.006,rear*factor)
    if abs(dy)+abs(dz)<.00015:
        newpos.append(p);continue
    moved.append((x,y,z,dy,dz,d))
    newpos.append((x,y+dy,z+dz))
assert len(moved)>=8,('No meaningful right shoulder adjustment; abort, inspect donor',len(moved),right_candidates)
assert len(moved)<1500,('Overbroad right shoulder movement; abort',len(moved))
assert max(v[3] for v in moved)<=.0090001
assert min(v[4] for v in moved)>=-.0060001
assert all((p==q) for p,q in zip(pos,newpos) if p[1]>=1.58), 'Original upper Dad neck/face altered'
# Add independent new scan POSITION accessor. All original Stage15 buffers stay
# untouched, including photo textures, UVs, blend weights and native G9 body.
while len(data)%4:data.append(0)
start=len(data)
for p in newpos:data.extend(struct.pack('<fff',*p))
g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(newpos)*12,'target':34962})
g['accessors'].append({'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':5126,
    'count':len(newpos),'type':'VEC3',
    'min':[min(p[j] for p in newpos) for j in range(3)],
    'max':[max(p[j] for p in newpos) for j in range(3)]})
scan['attributes']['POSITION']=len(g['accessors'])-1
assert all(scan['attributes'][k]==v for k,v in oldattrs.items() if k!='POSITION')
assert json.dumps(g['meshes'][1],sort_keys=True)==body_json
data.extend(b'\0'*((-len(data))%4))
g['buffers'][0]['byteLength']=len(data)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
jb+=b' '*((-len(jb))%4)
length=12+8+len(jb)+8+len(data)
out=(struct.pack('<4sII',b'glTF',2,length)+struct.pack('<I4s',len(jb),b'JSON')+jb+
     struct.pack('<I4s',len(data),b'BIN\x00')+data)
assert len(out)==length
parsed=json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])
assert len(parsed['skins'][0]['joints'])==138 and len(parsed['meshes'])==2
model='Dad_Stage16_Right_Shoulder_Local_Mesh_Fit.glb'
(OUT/model).write_bytes(out)

template=TEMPLATE.read_bytes()
assert sha(template)==T_SHA
html=template.decode('utf8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,re.S); assert m
html=html[:m.start(2)]+base64.b64encode(out).decode()+html[m.end(2):]
html,a=re.subn(r'<title>.*?</title>','<title>Dad Stage16 - right shoulder mesh fit trial</title>',html,count=1,flags=re.I|re.S)
assert a
html,a=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
               '<h1>DAD STAGE16 - RIGHT SHOULDER TRUE MESH FIT</h1>',
               html,count=1,flags=re.I|re.S)
assert a
# Fix stale inherited "Yan V8/Jennie V5" footer confusion without editing
# model HTML's embedded minified JS: targeted DOM text nodes only.
cleaner="""<script id="dad16-footer-clean">
(function(){
function clean(){
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
let n;while((n=w.nextNode())){
if(!n.parentElement||/SCRIPT|STYLE/.test(n.parentElement.tagName))continue;
if(/Yan V8|Jennie V5|authentic DAZ Charm Hair/i.test(n.nodeValue||'')){
n.nodeValue='Dad Stage16: genuine Genesis 9 / original Dad photo scan. Right shoulder mesh-fit QA, no shirt; not final.';
}
}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',clean);
else clean();
})();
</script>"""
css="""<style>@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}button{min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}</style>"""
stop=html.lower().rfind('</body>'); assert stop>0
html=html[:stop]+css+cleaner+html[stop:]
verify=re.search(pat,html,re.S)
assert verify and sha(base64.b64decode(''.join(verify.group(2).split())))==sha(out)
viewer='Dad_Stage16_Right_Shoulder_Mesh_3D_Viewer.html'
(OUT/viewer).write_text(html,encoding='utf-8')
report={
 'stage':'Stage16 right posterior shoulder localized physical mesh overlap trial',
 'source_stage15_sha256':IN_SHA,'dad_right_g9_bones':right_candidates,
 'dad_right_world_x_sign':right_sign,
 'G9_right_shoulder_body_donor_vertices':len(right_body),
 'right_scan_vertex_matches':matched,'scan_vertices_moved':len(moved),
 'max_scan_vertical_shift_mm':max(v[3] for v in moved)*1000,
 'max_scan_rearward_shift_mm':-min(v[4] for v in moved)*1000,
 'median_positive_scan_below_body_gap_mm':(statistics.median(positive_gaps)*1000 if positive_gaps else None),
 'original_upper_face_neck_untouched':True,'scan_UV_original_texture_untouched':True,
 'original_138_bone_G9_native_body_and_skin_weights_untouched':True,
 'no_fake_mesh_no_shirt':True,'watertight_weld':False,
 'owner_approved':False,'human_motion_visual_approval':False,
 'new_model':model,'model_bytes':len(out),'model_sha256':sha(out),
 'viewer':viewer,'viewer_bytes':(OUT/viewer).stat().st_size,
 'viewer_sha256':sha((OUT/viewer).read_bytes())
}
(OUT/'STAGE16_RIGHT_SHOULDER_LOCAL_MESH_QA.json').write_text(json.dumps(report,indent=2))
print('DAD_STAGE16_LOCAL_RIGHT_SHOULDER_ALIGNMENT_TRIAL_BUILT',json.dumps(report),flush=True)
