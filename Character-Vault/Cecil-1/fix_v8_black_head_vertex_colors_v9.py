#!/usr/bin/env python3
"""PBR-safe V9 GLB fix: remove dark scan vertex-color multiplier ONLY from Dad's head mesh.

V8 has COLOR_0 on its *separate head mesh*, unlike the older merged successful
color model. Its original photographic skin texture is embedded intact. WebGL
multiplies texture by COLOR_0, leading to black-looking skin.
No geometry, transforms, joints, weights, UVs, textures or base materials altered.
"""
import hashlib, json, struct, sys
from pathlib import Path

SRC=Path('/tmp/cecil-v9-input/Cecil1_Dad_ContouredNeck_Overlay_V8.glb')
DST=Path('/tmp/cecil-v9-output/Cecil1_Dad_V9_HeadColorRestored.glb')
EXPECTED_SHA='46c333240b459dd2550f38e24f949004ac8f3ad649f03386c93331f2d537b6e9'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 original=SRC.read_bytes()
 assert sha(original)==EXPECTED_SHA
 assert original[:4]==b'glTF' and struct.unpack_from('<I',original,8)[0]==len(original)
 length,typ=struct.unpack_from('<II',original,12)
 assert typ==0x4e4f534a
 js=json.loads(original[20:20+length].decode('utf-8'))
 offset=20+length
 bin_length,bin_type=struct.unpack_from('<II',original,offset)
 assert bin_type==0x004e4942
 bin_data=original[offset+8:offset+8+bin_length]
 assert offset+8+bin_length==len(original)
 assert len(js['meshes'])>=2
 # Strong unique source identity: the named Dad's ORIGINAL separate head mesh.
 matches=[m for m in js['meshes'] if m.get('name')=='Mesh_0']
 assert len(matches)==1, 'unexpected head mesh layout'
 head=matches[0]
 removed=[]
 for p in head['primitives']:
  attr=p['attributes']
  assert 'POSITION' in attr and 'NORMAL' in attr and 'TEXCOORD_0' in attr
  assert 'JOINTS_0' in attr and 'WEIGHTS_0' in attr
  assert 'COLOR_0' in attr, 'source head lacks vertex-color problem'
  mat=js['materials'][p['material']]
  assert mat.get('name','').startswith('tripo_material'), 'incorrect head material'
  assert mat['pbrMetallicRoughness']['baseColorTexture']['index']>=0,'photographic map missing'
  removed.append(attr.pop('COLOR_0'))
 assert removed and len(removed)==len(head['primitives'])
 assert sum('COLOR_0' in p['attributes'] for mesh in js['meshes'] for p in mesh['primitives'])==0
 assert len(js['skins'])==1 and len(js['skins'][0]['joints'])==138
 # JSON chunk changes alone; byte-for-byte original BIN, including every vertex,
 # UV, joint weight, face index and embedded texture, carried over unchanged.
 newjson=json.dumps(js,separators=(',',':'),ensure_ascii=False).encode('utf8')
 newjson+=b' '*((-len(newjson))%4)
 assert len(bin_data)%4==0
 output=b'glTF'+struct.pack('<II',2,12+8+len(newjson)+8+len(bin_data))
 output+=struct.pack('<II',len(newjson),0x4e4f534a)+newjson
 output+=struct.pack('<II',len(bin_data),0x004e4942)+bin_data
 DST.parent.mkdir(parents=True,exist_ok=True)
 DST.write_bytes(output)
 assert DST.stat().st_size==len(output)
 with DST.open('rb') as f:check=f.read()
 checklen,=struct.unpack_from('<I',check,12)
 checkjson=json.loads(check[20:20+checklen])
 assert 'COLOR_0' not in checkjson['meshes'][1]['primitives'][0]['attributes']
 assert check[20+checklen+8:]==bin_data
 qa=dict(status='glTF vertex color multiplier removed from Dad scan ONLY; no face or body geometry edits',
   original_sha256=EXPECTED_SHA,new_sha256=sha(output),
   original_bin_sha256=sha(bin_data),new_bin_sha256=sha(check[20+checklen+8:]),
   copied_binary_buffer_exact=True,removed_head_COLOR_0_accessors=removed,
   head_base_color_texture_preserved=True,materials_unchanged=True,
   mesh_attribute_positions_unchanged=True,rig_joints=138,source_model_nonwatertight=True,
   owner_appearance_approved=False,viewer_visual_test_pending=True)
 (DST.parent/'Cecil1_Dad_V9_HeadColor_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
 print('HEAD_VERTEX_COLOR_MULTIPLIER_REMOVED',json.dumps(qa),flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:
  print('V9_HEAD_COLOR_FIX_FAILED',e,file=sys.stderr);raise
