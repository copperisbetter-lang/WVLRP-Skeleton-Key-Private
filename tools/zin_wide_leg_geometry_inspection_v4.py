#!/usr/bin/env python3
"""V4: wide hip-abduction elbows-and-knees inspection, gray + wireframe; original Zin immutable."""
from pathlib import Path
import hashlib,json,base64,struct
root=Path('Character-Vault/Zin')
model=root/'Zin_G8F_Rigged_Model.glb'
data=model.read_bytes()
expected='6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be'
assert hashlib.sha256(data).hexdigest()==expected and len(data)==7428060
assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
src=Path('tools/zin_elbows_and_knees_ground_pose_v3.py').read_text('utf8')
html=src.split("html=r'''",1)[1].split("'''",1)[0]
def replace_once(a,b,n=1):
 global html
 assert html.count(a)==n, f'Unexpected V3 source match ({html.count(a)}): {a[:110]}'
 html=html.replace(a,b)
replace_once('Zin · Elbows and Knees · Ground Pose V3','Zin · Wide-Leg Anatomy Geometry Inspection V4')
replace_once('Elbows and knees · actual preserved Genesis 8 model · V3','Ground pose · wide hip abduction · material inspection · V4')
replace_once(
 '<div class="row" style="margin-top:7px"><button id="side">Side view</button><button id="front">Front</button><button id="rear">Rear</button><button id="toggleRig">Skeleton</button></div>',
 '<div class="row" style="margin-top:7px"><button id="rear">Rear</button><button id="front">Front</button><button id="side">Side</button><button id="lowrear">Low rear</button></div>'
 '<div class="row" style="margin-top:7px"><button id="clay">Gray mesh</button><button id="wire">Wireframe</button><button id="color">Texture</button><button id="toggleRig">Bones</button></div>'
 '<div class="row" style="margin-top:7px"><button id="maxspread">Maximum spread</button><button id="normalspread">Neutral spacing</button></div>')
replace_once('Knee spacing</label><input id="spread" type="range" min="0" max="30" step="1" value="10"',
             'Hip spread / side</label><input id="spread" type="range" min="0" max="80" step="1" value="70"')
replace_once("Zin loads already in the elbows-and-knees position. Drag to rotate; pinch to zoom.",
             "Zin loads on elbows and knees with both hips abducted. Check gray mesh and wireframe to distinguish actual geometry from the texture.")
replace_once("const ctl=new OrbitControls(cam,renderer.domElement);\nctl.enableDamping=true;ctl.enablePan=false;ctl.minDistance=1.2;ctl.maxDistance=7;",
             "const ctl=new OrbitControls(cam,renderer.domElement);\nctl.enableDamping=true;ctl.enablePan=false;ctl.minDistance=.8;ctl.maxDistance=15;")
replace_once(
 "let root=null,bone={},defaults={},restRoot=null,skeleton=null,poseMode=true,showRig=false;",
 "let root=null,bone={},defaults={},restRoot=null,skeleton=null,poseMode=true,showRig=false;\n"
 "let skinParts=[],materialMode='color',currentView='rear';\n"
 "function showMaterial(mode){\n"
 " materialMode=mode;\n"
 " for(const part of skinParts){\n"
 "  if(mode==='color'){part.object.material=part.wasArray?part.original.slice():part.original[0];continue;}\n"
 "  const next=part.original.map(()=>mode==='wire'?\n"
 "    new THREE.MeshBasicMaterial({color:0x77dae5,wireframe:true,side:THREE.DoubleSide}):\n"
 "    new THREE.MeshStandardMaterial({color:0xbab8b2,roughness:1,metalness:0,side:THREE.DoubleSide}));\n"
 "  part.object.material=part.wasArray?next:next[0];\n"
 " }\n"
 " for(const b of ['clay','wire','color'])$(b).classList.toggle('active',b===mode);\n"
 "}\n"
 "$('clay').onclick=()=>showMaterial('clay');\n"
 "$('wire').onclick=()=>showMaterial('wire');\n"
 "$('color').onclick=()=>showMaterial('color');\n"
 "$('maxspread').onclick=()=>{$('spread').value='80';poseMode=true;doPose()};\n"
 "$('normalspread').onclick=()=>{$('spread').value='12';poseMode=true;doPose()};\n"
)
replace_once(
 """function frame(which){
 const d=2.9,t=new THREE.Vector3(0,.48,.08);
 ctl.target.copy(t);
 const pts={side:[d,1.25,.15],front:[0,1.25,d],rear:[0,1.25,-d]};
 const p=pts[which]||pts.side;cam.position.set(...p);ctl.update();
}
frame('side');""",
 """function frame(which){
 currentView=which;
 let d=3.8;const t=new THREE.Vector3(0,.7,0);
 if(root){
  root.updateMatrixWorld(true);
  const bb=new THREE.Box3().setFromObject(root,true);
  if(!bb.isEmpty()){
   const sz=bb.getSize(new THREE.Vector3());
   t.copy(bb.getCenter(new THREE.Vector3()));
   t.y+=.06;
   const vfov=THREE.MathUtils.degToRad(cam.fov);
   const hfov=2*Math.atan(Math.tan(vfov/2)*cam.aspect);
   d=Math.max(3.8,Math.min(14,1.65*Math.max((sz.y/2)/Math.tan(vfov/2),(Math.max(sz.x,sz.z)/2)/Math.tan(hfov/2))));
  }
 }
 ctl.target.copy(t);
 if(which==='front')cam.position.set(t.x,t.y+.3,t.z+d);
 else if(which==='rear')cam.position.set(t.x,t.y+.3,t.z-d);
 else if(which==='lowrear')cam.position.set(t.x,t.y-.45,t.z-d);
 else cam.position.set(t.x+d,t.y+.3,t.z);
 ctl.update();
}
frame('rear');""")
replace_once("$('rear').onclick=()=>frame('rear');","$('rear').onclick=()=>frame('rear');\n$('lowrear').onclick=()=>frame('lowrear');")
replace_once("ctl.target.set(0,.95,0);cam.position.set(3,1.4,2);ctl.update();", "frame('side');")
replace_once("const dip=Number($('torso').value),spr=Number($('spread').value)/100,arms=",
             "const dip=Number($('torso').value),spr=Math.tan(THREE.MathUtils.degToRad(Number($('spread').value))),arms=")
replace_once(
 """ ctl.target.set(0,.5,.10);ctl.update();
}""",
 """ frame(currentView);
}""")
replace_once(
 """$('msg').textContent='Real Zin on her elbows and knees. Drag to rotate; pinch to zoom. Tap Adjust to fine-tune the pose.';""",
 """$('msg').textContent='Wide hip spread on the original rig. Switch Texture / Gray mesh / Wireframe to inspect edges. Side, rear, front, and low-rear angles. No asset edits.';""")
replace_once(
 "addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});",
 "addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);frame(currentView)});")
replace_once(
 """  root.traverse(o=>{if(o.isBone)bone[o.name]=o});""",
 """  root.traverse(o=>{
   if(o.isBone)bone[o.name]=o;
   if(o.isSkinnedMesh)skinParts.push({object:o,wasArray:Array.isArray(o.material),
       original:Array.isArray(o.material)?o.material.slice():[o.material]});
  });""")
replace_once("""  doPose();
 },error=>""","""  doPose();
  showMaterial('clay');
 },error=>""")
# Prevent cut/paste spacing error from source V3.
html=html.replace("$ (k).value","$(k).value")
assert html.count('id="glbData"')==1
assert html.count('min="0" max="80"')==1
assert "aim(bone.lThigh,bone.lShin" in html
assert "aim(bone.rThigh,bone.rShin" in html
assert "new THREE.MeshBasicMaterial({color:0x77dae5,wireframe:true" in html
html=html.replace("__GLB_BASE64__",base64.b64encode(data).decode('ascii'))
output=root/'Zin_Wide_Leg_Geometry_Inspection_V4.html'
output.write_text(html,'utf8')
qa={"model":"Zin","version":"V4","scope":"Wide hip abduction while on elbows and knees, gray mesh/wireframe inspection only","source_original_glb_sha256":expected,
"original_zip_sha256":"3cb141287c304c3d3c291f4f1605b8367bb2a86a3e27c4335a859fd0f0571101",
"abduction_slider":"0-80 degrees per hip; default 70; maximum button 80",
"view":["rear","front","side","lowrear"],
"render_modes":["gray mesh","wireframe","original texture"],"preserves_original":True,
"output_path":str(output),"output_bytes":output.stat().st_size,
"output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
"visual_validation":"PENDING physical screenshot and user phone QA"}
(root/'ZIN_WIDE_LEG_GEOMETRY_V4_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
print(json.dumps(qa,indent=2))
