"""Dad Stage15 isolated, non-destructive lower-rear scan shelf cleanup.
Input: exact saved Stage14 genuine G9 + original scanned Dad. New GLB only.
No artificial connector, original face/beard/chin/photo UVs/rig untouched.
Not a watertight weld; bare-seam human inspection mandatory.
"""
from pathlib import Path
import base64, hashlib, json, re, struct

ROOT=Path('/tmp/dad15')
OUT=Path('/tmp/dad15-out')
OUT.mkdir(parents=True,exist_ok=True)
INPUT=ROOT/'Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb'
TEMPLATE=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
SHA_IN='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
SHA_TEMPLATE='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
def sha(b):return hashlib.sha256(b).hexdigest()
data=INPUT.read_bytes()
assert sha(data)==SHA_IN and data[:4]==b'glTF'
jlen=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+jlen])
bin_offset=20+jlen+8
assert data[bin_offset-4:bin_offset]==b'BIN\x00'
binary=bytearray(data[bin_offset:])
assert len(g['skins'][0]['joints'])==138 and len(g['meshes'])==2
scan=g['meshes'][0]['primitives'][0]
native_body_snapshot=json.dumps(g['meshes'][1],sort_keys=True)
original_attributes=dict(scan['attributes'])
types={5121:('B',1),5123:('H',2),5125:('I',4),5126:('f',4)}
sizes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(accessor_id):
    a=g['accessors'][accessor_id]
    view=g['bufferViews'][a['bufferView']]
    fmt,byte_size=types[a['componentType']]
    n=sizes[a['type']]
    start=view.get('byteOffset',0)+a.get('byteOffset',0)
    stride=view.get('byteStride',n*byte_size)
    return [struct.unpack_from('<'+fmt*n,binary,start+i*stride) for i in range(a['count'])]
pos=read(scan['attributes']['POSITION'])
oldidx=[int(x[0]) for x in read(scan['indices'])]
assert len(pos)==16300 and len(oldidx)%3==0
def smooth(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a)))
    return t*t*(3-2*t)
def contour(p):
    x,y,z=map(float,p)
    # Exact earlier Stage13 source rear-depth boundary; do not move head at all.
    rear=smooth(-0.04,0.07,-z)
    lateral=smooth(0.045,0.165,abs(x))
    prior=1.471+0.041*smooth(-0.10,0.05,0.05-z)
    # Curved U-shaped contour: central nape remains down, lateral back
    # shoulder shelf is lifted out of original scan; native G9 stays visible.
    extra=0.051*rear*lateral
    return min(1.563,prior+extra)
kept=[]
removed=0
for i in range(0,len(oldidx),3):
    tri=oldidx[i:i+3]
    if all(float(pos[v][1])>=contour(pos[v]) for v in tri):
        kept.extend(tri)
    else:
        removed+=1
assert removed>10,('No actual trim performed',removed)
assert removed<len(oldidx)//3*0.22,('Over-aggressive trim, abort',removed)
# Prove every kept triangle existed in Stage14; all positions, UVs, skin
# weights, photo images, bone hierarchy and genuine G9 body are unchanged.
assert all(0<=v<len(pos) for v in kept)
while len(binary)%4:binary.append(0)
off=len(binary)
for v in kept:binary.extend(struct.pack('<I',v))
g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(kept)*4,'target':34963})
g['accessors'].append({'bufferView':len(g['bufferViews'])-1,'byteOffset':0,
                      'componentType':5125,'count':len(kept),'type':'SCALAR'})
scan['indices']=len(g['accessors'])-1
g['buffers'][0]['byteLength']=len(binary)
assert scan['attributes']==original_attributes
assert json.dumps(g['meshes'][1],sort_keys=True)==native_body_snapshot
payload=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
payload+=b' '*((-len(payload))%4)
binary+=b'\x00'*((-len(binary))%4)
g['buffers'][0]['byteLength']=len(binary)
payload=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
payload+=b' '*((-len(payload))%4)
total=12+8+len(payload)+8+len(binary)
glb=(struct.pack('<4sII',b'glTF',2,total)
    +struct.pack('<I4s',len(payload),b'JSON')+payload
    +struct.pack('<I4s',len(binary),b'BIN\x00')+binary)
assert len(glb)==total
newg=json.loads(glb[20:20+struct.unpack_from('<I',glb,12)[0]])
assert len(newg['skins'][0]['joints'])==138 and len(newg['meshes'])==2
model_name='Dad_Stage15_Natural_Nape_Contour_Bare.glb'
(OUT/model_name).write_bytes(glb)

template=TEMPLATE.read_bytes()
assert sha(template)==SHA_TEMPLATE
html=template.decode('utf-8')
pattern=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
match=re.search(pattern,html,re.S)
assert match
encoded=base64.b64encode(glb).decode('ascii')
html=html[:match.start(2)]+encoded+html[match.end(2):]
html,n=re.subn(r'<title>.*?</title>','<title>Dad Stage15 - genuine bare nape seam trial</title>',html,count=1,flags=re.I|re.S)
assert n
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
              '<h1>DAD STAGE15 - BARE NECK / REAR SHELF QA ONLY</h1>',
              html,count=1,flags=re.I|re.S)
assert n
overlay="<style>@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}button{min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}</style>"
end=html.lower().rfind('</body>')
assert end>0
html=html[:end]+overlay+html[end:]
viewer_name='Dad_Stage15_Bare_Contour_3D_Viewer.html'
(OUT/viewer_name).write_text(html,encoding='utf-8')
check=re.search(pattern,html,re.S)
assert check and sha(base64.b64decode(''.join(check.group(2).split())))==sha(glb)
report={
 'stage':'Stage15 isolated trial: rounded lower rear original-scan shelf trim',
 'exact_source_stage14_sha256':SHA_IN,'original_native_g9_bones':138,
 'new_model':model_name,'model_bytes':len(glb),'model_sha256':sha(glb),
 'viewer':viewer_name,'viewer_bytes':(OUT/viewer_name).stat().st_size,
 'viewer_sha256':sha((OUT/viewer_name).read_bytes()),
 'source_scan_vertices_preserved':16300,
 'native_g9_mesh_unchanged':True,'native_g9_skin_weights_unchanged':True,
 'scan_vertex_coords_UVs_skin_weights_unchanged':True,
 'face_chin_beard_original_materials_unchanged':True,
 'stage14_scan_triangles_in':len(oldidx)//3,
 'stage15_scan_triangles_kept':len(kept)//3,
 'lower_rear_scan_triangles_removed':removed,
 'new_fake_connector_geometry':False,'shirt_added':False,
 'head_turn_visual_QA_passed':False,'owner_approved':False,
 'watertight_weld':False,'game_ready':False}
(OUT/'STAGE15_NAPE_CONTOUR_QA.json').write_text(json.dumps(report,indent=2))
print('DAD_STAGE15_BARE_CONTOUR_BINARY_AND_VIEWER_CREATED',json.dumps(report),flush=True)
