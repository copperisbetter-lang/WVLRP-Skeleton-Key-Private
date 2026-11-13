#!/usr/bin/env python3
"""Dad G9 male age-73 body, version 7. Source-original, face stays separate."""
import base64, gzip, hashlib, io, json, re, struct, zipfile
from pathlib import Path
import numpy as np
ROOT=Path("/mnt/data")
PACK=ROOT/"Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip"
DAZ=ROOT/"IM00086958-01_Genesis9StarterEssentials1Of3.zip"
DAZ2=ROOT/"IM00086958-02_Genesis9StarterEssentials2Of3.zip"
NAME="Dad_G9_Male_Stout_Age73_Body_V7"
SRC="Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs.glb"
VIEW="Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs_Viewer.html"
UVFILE="Yan_G9_Original_DAZ_SkinUV_Assets.zip"
WEIGHTS={"Masculine":1.0,"Stocky":0.74,"Portly":0.48,"Older":0.65,"Heavy":0.22}
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
assert sha_file(PACK)=="ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6"
assert sha_file(DAZ)=="4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745"
assert sha_file(DAZ2)=="531fd84a65486b9cde09845df19174624c5c0b904f5ae626a649000f25e3e371"
with zipfile.ZipFile(PACK) as z:
 assert z.testzip() is None
 expect={x["name"]:x["sha256"] for x in json.loads(z.read("YAN_V1_V9_ARCHIVE_MANIFEST.json"))["files"]}
 source=z.read(SRC);html=z.read(VIEW).decode();uvbytes=z.read(UVFILE)
 assert all(sha(v)==expect[k] for k,v in ((SRC,source),(VIEW,html.encode()),(UVFILE,uvbytes)))
assert source[:4]==b"glTF"
chunks=[];off=12
while off<len(source):
 size,typ=struct.unpack_from("<II",source,off);off+=8
 chunks.append((typ,source[off:off+size]));off+=size
assert off==len(source) and [v[0] for v in chunks]==[0x4e4f534a,0x004e4942]
g=json.loads(chunks[0][1]);buf=bytearray(chunks[1][1])
assert len(g["skins"][0]["joints"])==138
m=g["meshes"][0];parts=m["primitives"]
def read_accessor(i):
 a=g["accessors"][i];v=g["bufferViews"][a["bufferView"]]
 dt={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a["componentType"]]
 dims={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
 off=v.get("byteOffset",0)+a.get("byteOffset",0)
 return np.frombuffer(buf,dtype=dt,count=a["count"]*dims,offset=off).reshape(-1,dims).copy()
base=read_accessor(parts[0]["attributes"]["POSITION"])
assert base.shape==(25772,3)
with zipfile.ZipFile(DAZ) as z:
 def read_dsf(path):
  b=z.read(path);return json.loads(gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b)
 source_geo=read_dsf("Content/data/Daz 3D/Genesis 9/Base/Genesis9.dsf")["geometry_library"][0]
 vertices=np.asarray(source_geo["vertices"]["values"],dtype=np.float32)
 polygons=source_geo["polylist"]["values"]
 assert len(vertices)==25182
 with zipfile.ZipFile(io.BytesIO(uvbytes)) as uz:
  paths=[s for s in uz.namelist() if s.endswith("Base Multi UDIM.dsf")]
  assert len(paths)==1
  b=uz.read(paths[0]);uv=json.loads(gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b)["uv_set_library"][0]
 extras={(int(p),int(c)):int(i) for p,c,i in uv["polygon_vertex_indices"]}
 seen=set();mapping=[]
 for p,poly in enumerate(polygons):
  for c,original in enumerate(poly[2:]):
   ix=int(original);key=(ix,extras.get((p,c),ix),int(poly[1]))
   if key not in seen:seen.add(key);mapping.append(ix)
 mapping=np.asarray(mapping,dtype=np.int32)
 assert mapping.shape==(25772,)
 files=[x for x in z.namelist() if x.startswith("Content/data/Daz 3D/Genesis 9/Base/Morphs/Daz 3D/") and x.lower().endswith(".dsf")]
 def find_morph(label):
  patterns={
   "Masculine":r"BaseMasculine_body_bs_Body\.dsf$",
   "Stocky":r"(?:body_bs_|Body)?Stocky\.dsf$",
   "Portly":r"(?:body_bs_|Body)?Portly\.dsf$",
   "Older":r"(?:body_bs_|Body)?Older\.dsf$",
   "Heavy":r"(?:body_bs_|Body)?Heavy\.dsf$"}
  names=[x for x in files if re.search(patterns[label],x,re.I)]
  if not names:names=[x for x in files if label.lower() in x.rsplit("/",1)[-1].lower()]
  for fn in sorted(names,key=lambda x:(0 if "daz 3d" in x.lower() else 1,len(x))):
   obj=read_dsf(fn)
   for mod in obj.get("modifier_library",[]):
    vals=mod.get("morph",{}).get("deltas",{}).get("values",[])
    if not vals:continue
    a=np.asarray(vals,dtype=np.float32);ids=a[:,0].astype(np.int64)
    if ids.min()<0 or ids.max()>=len(vertices):continue
    delta=np.zeros_like(vertices);np.add.at(delta,ids,a[:,1:4])
    return fn,delta,len(vals)
  return None,np.zeros_like(vertices),0
 movement=np.zeros_like(vertices);selected={}
 for label,weight in WEIGHTS.items():
  path,delta,count=find_morph(label);selected[label]={"file":path,"native_deltas":count,"weight":weight}
  if label=="Masculine":assert count>1000,"G9 masculine native morph missing"
  if path:assert "/Genesis 9/Base/Morphs/Daz 3D/" in path and "G9 Base Bra" not in path,("Not a native G9 base body morph",path)
  movement+=delta*weight
  print("DAZ_NATIVE_BODY_MORPH",label,selected[label],flush=True)
# Body sculpt fallbacks are logged, not falsely reported as original DAZ morphs.
# Axes of original G9: x=width, y=height, z=depth (forward +z).
height=float(np.ptp(base[:,1]));native=float(np.ptp(vertices[:,1]))*0.01
factor=height/native
assert .88<factor<1.15,(height,native,factor)
# IMPORTANT: prior Yan V8 GLB surface was derived from a feminine/manual face source.
# Rebuild from true original NEUTRAL DAZ Genesis9 native vertices first, THEN add
# authentic BaseMasculine and body morphology. Reuse only topology/rig/materials.
v=((vertices+movement)[mapping]*0.01*factor).astype(np.float32)
fy=(v[:,1]-v[:,1].min())/np.ptp(v[:,1])
def bump(y,s):return np.exp(-.5*((fy-y)/s)**2)
fallback=[]
if not selected["Stocky"]["native_deltas"]:
 w=.061*bump(.79,.10)*np.clip(np.abs(v[:,0])/.26,0,1)
 v[:,0]+=np.sign(v[:,0])*w;fallback.append("broad shoulders geometric adjustment")
if not selected["Portly"]["native_deltas"]:
 w=.034*bump(.55,.10)*np.clip((v[:,2]+.08)/.18,0,1)
 v[:,2]+=w;fallback.append("fuller waist geometric adjustment")
if not selected["Heavy"]["native_deltas"]:
 w=.009*bump(.52,.16)*np.clip(np.abs(v[:,0])/.15,0,1)
 v[:,0]+=np.sign(v[:,0])*w;fallback.append("heavier torso geometric adjustment")
# Extra natural stocky shaping for broad torso and fuller lower belly,
# deliberately smooth along original G9 topology, with no clothing morphs.
chest=bump(.715,.105)*np.clip((v[:,2]+.07)/.18,0,1)
v[:,2]+=.011*chest
thigh=bump(.345,.085)*np.clip(np.abs(v[:,0])/.22,0,1)
v[:,0]+=np.sign(v[:,0])*.002*thigh
# Owner reference: stronger shoulder-to-hip taper and slimmer upper thighs.
# Keep the G9 rig, UVs, original skin, neutral head mesh and topology intact.
hips=np.exp(-.5*((fy-.450)/.065)**2)
thighs=np.exp(-.5*((fy-.345)/.090)**2)
lower_waist=np.exp(-.5*((fy-.535)/.065)**2)
lateral_taper=np.maximum(0.12*hips,0.12*thighs)
lateral_taper=np.maximum(lateral_taper,0.055*lower_waist)
v[:,0]*=(1.0-lateral_taper)
lower_belly=np.exp(-.5*((fy-.525)/.095)**2)
v[:,2]-=.010*lower_belly*np.clip((v[:,2]+.06)/.20,0,1)
print('DAD_V7_SOURCE_SHAPE',{'hip_thigh_taper':0.12,'lower_waist_taper':0.055,'shoulders_unchanged':True},flush=True)
# Correct V6 over-taper: reference has a broader mature ribcage + midsection.
# Smoothly widen CENTRAL TORSO only: no shoulders/arms, hips, or thigh bulking.
torso_breadth=np.exp(-.5*((fy-.625)/.097)**2)
waist_breadth=np.exp(-.5*((fy-.535)/.063)**2)
core_mask=np.clip((0.39-np.abs(v[:,0]))/.15,0,1)
core_mask=core_mask*core_mask*(3-2*core_mask)
torso_width=(.265*torso_breadth+.100*waist_breadth)*core_mask
v[:,0]*=(1.0+torso_width)
# Modest 73-year-old natural belly in front, without widening hips.
belly=np.exp(-.5*((fy-.565)/.089)**2)
front_mask=np.clip((v[:,2]+.055)/.19,0,1)
front_mask=front_mask*front_mask*(3-2*front_mask)
v[:,2]+=.023*belly*front_mask
print('DAD_V7_REFERENCE_TORSO',{'midtorso_max_widening':.265,
 'lower_waist_widening':.100,'belly_forward_m':.023,
 'hip_thigh_narrowing_kept':True,'shoulders_unchanged':True},flush=True)
assert np.isfinite(v).all()
# Original owner-owned DAZ Genesis9 MASCULINE 04 skin images, never Yan's female skin.
MALE_MAPS={}
with zipfile.ZipFile(DAZ2) as malezip:
 members=malezip.namelist()
 for region,udim,texid in [('Arms','1004',5),('Head','1001',7),
                           ('Legs','1003',8),('Body','1002',9),('Nails','1005',6)]:
  fn='G9Masculine04_'+region+'_D_'
  candidates=[name for name in members if name.split('/')[-1].lower().startswith(fn.lower()) and name.lower().endswith('.jpg')]
  if len(candidates)!=1:print('MALE_TEXTURE_REGIONS_AVAILABLE',[x.split('/')[-1] for x in members if 'masculine04_' in x.lower() and '_d_' in x.lower()][:100],flush=True)
  assert len(candidates)==1,('Authentic male texture missing',fn,candidates)
  raw=malezip.read(candidates[0])
  assert len(raw)>10000 and raw[:2]==b'\xff\xd8',('Bad JPEG',fn)
  if region=='Body':
   assert sha(raw)=='14a766efd4316d0aa004e5b2bfbf65b2af0416d4a34dd839fef06b71fe0ea712','Original masculine torso hash mismatch'
  assert texid<len(g['textures']),(texid,len(g['textures']))
  imgindex=g['textures'][texid]['source']
  while len(buf)%4:buf.append(0)
  off=len(buf);buf.extend(raw)
  g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(raw)})
  g['images'][imgindex].pop('uri',None)
  g['images'][imgindex]['bufferView']=len(g['bufferViews'])-1
  g['images'][imgindex]['mimeType']='image/jpeg'
  MALE_MAPS[region]={'path':candidates[0],'sha256':sha(raw),'image':imgindex,'texture':texid}
print('DAZ_G9_MASCULINE04_REAL_SKIN_PASS',MALE_MAPS,flush=True)

tri=np.concatenate([read_accessor(p["indices"]).reshape(-1,3) for p in parts]).astype(np.int32)
def normals(pos):
 p=pos[tri];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 n=np.zeros_like(pos)
 for k in range(3):np.add.at(n,tri[:,k],cross)
 lengths=np.linalg.norm(n,axis=1);lengths[lengths<1e-8]=1.
 return (n/lengths[:,None]).astype(np.float32)
def append_array(arr):
 arr=np.ascontiguousarray(arr,dtype=np.float32)
 while len(buf)%4:buf.append(0)
 at=len(buf);buf.extend(arr.tobytes())
 g["bufferViews"].append({"buffer":0,"byteOffset":at,"byteLength":arr.nbytes,"target":34962})
 g["accessors"].append({"bufferView":len(g["bufferViews"])-1,"byteOffset":0,"componentType":5126,"count":len(arr),"type":"VEC3","min":arr.min(axis=0).tolist(),"max":arr.max(axis=0).tolist()})
 return len(g["accessors"])-1
pi=append_array(v);ni=append_array(normals(v))
for p in parts:
 p["attributes"]["POSITION"]=pi
 p["attributes"]["NORMAL"]=ni
 # Undo old Yan blush/makeup baked in glTF vertex colors
 p["attributes"].pop("COLOR_0",None)
# Fail-fast continuity check. Clothing morphs must never tear native body triangles.
verts=v[tri]
e=np.concatenate([np.linalg.norm(verts[:,1]-verts[:,0],axis=1),
                  np.linalg.norm(verts[:,2]-verts[:,1],axis=1),
                  np.linalg.norm(verts[:,0]-verts[:,2],axis=1)])
assert float(e.max())<.16,('Torn mesh, unusually long edge',float(e.max()))
assert float(np.percentile(e,99.9))<.12
assert all((o['file'] is None or '/Genesis 9/Base/Morphs/Daz 3D/' in o['file']) for o in selected.values())
print('GEOMETRY_CONTINUITY_NO_CLOTHING_MORPHS_PASS',float(e.max()),flush=True)
m["weights"]=[0,0,0]
for node in g["nodes"]:
 if node.get("mesh")==0:node["weights"]=[0,0,0]
m.setdefault("extras",{})["dadG9BodyV7"]={"targetAge":73,"bodyProportionTarget":"Owner reference: mature torso broad through midsection, natural belly, narrow male hips and thighs","nativeMorphs":selected,"fallbacks":fallback,
 "headAttached":False,"nativeSkeletonJoints":138,"authenticMasculine04Skin":True,
 "bodyOnly":True,"ownerApproved":False}
g["asset"]["generator"]="Original Genesis9 neutral native masculine G9 with 138 bones / Dad V7"
g["buffers"][0]["byteLength"]=len(buf)
b=json.dumps(g,separators=(",",":")).encode();b+=b" "*(-len(b)%4)
out=struct.pack("<4sII",b"glTF",2,12+8+len(b)+8+len(buf))+struct.pack("<II",len(b),0x4e4f534a)+b+struct.pack("<II",len(buf),0x004e4942)+buf
assert struct.unpack_from("<I",out,8)[0]==len(out)
(ROOT/(NAME+".glb")).write_bytes(out)
html=re.sub(r"<title>.*?</title>","<title>Dad - Genesis 9 Owner Reference Male Body V7</title>",html,count=1,flags=re.S)
html=re.sub(r"<h1>.*?</h1>","<h1>DAD / GENESIS 9 / MATURE TORSO / NARROW HIPS / V7</h1>",html,count=1,flags=re.S)
html=re.sub(r'<script id="yanV8NativeHeadController">.*?</script>','',html,flags=re.S)
html=html.replace("</head>","<style>#yanHeadLaura,#yanHeadKat,#yanHeadAmala,#yanSkinBar,#yanV8FaceBar{display:none!important}</style></head>",1)
html=html.replace("</body></html>",'<p style="padding:12px;color:#cff;font:13px system-ui">BODY PREVIEW ONLY. Approved Dad head not attached. Placeholder face and source skin are NOT final.</p></body></html>')
pattern=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
match=re.search(pattern,html,re.S)
assert match is not None
enc=base64.b64encode(out).decode()
html=html[:match.start(2)]+enc+html[match.end(2):]
assert base64.b64decode(re.search(pattern,html,re.S).group(2))==out
(ROOT/(NAME+"_ChromeViewer.html")).write_text(html)
qa={"nativeG9Bones":138,"meshVertices":len(v),"nativeMorphs":selected,"geometricFallbacks":fallback,"headAttached":False,
 "ageTarget":73,"maleSkin04":MALE_MAPS,"geometryContinuityMaximumEdge_m":float(e.max()),"noClothingMorphs":True,"slouchRequiresRigPose":True,
 "ownerApproved":False,"GLBSHA256":sha(out),"HTMLSHA256":sha(html.encode())}
(ROOT/(NAME+"_QA.json")).write_text(json.dumps(qa,indent=2))
print("DAD_G9_BODY_V7_BUILT",json.dumps(qa),flush=True)
