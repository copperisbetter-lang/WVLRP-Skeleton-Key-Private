"""Copy corrected skin UVs onto the exact approved asset and verify every protected attribute."""
from pathlib import Path
import numpy as np,struct,hashlib,json,sys
def read(path):
 raw=Path(path).read_bytes();n=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+n]),bytearray(raw[28+n:])
def get(g,b,idx):
 a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.ndarray((a['count'],n),dt,b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*n),dt.itemsize)).copy()
def block(data):
 buf.extend(b'\0'*(-len(buf)%4));off=len(buf);buf.extend(data);g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(data)));return len(g['bufferViews'])-1
def put(data,idx,component=None):
 a=dict(g['accessors'][idx]);a.pop('byteOffset',None);a['count']=len(data);a['bufferView']=block(data.tobytes())
 if component:a['componentType']=component
 if 'min' in a:a['min']=data.min(0).tolist()
 if 'max' in a:a['max']=data.max(0).tolist()
 g['accessors'].append(a);return len(g['accessors'])-1
g,buf=read(sys.argv[1]);ref,rb=read(sys.argv[2]);audit=[]
for p,q in zip(g['meshes'][1]['primitives'],ref['meshes'][1]['primitives'],strict=True):
 f=get(g,buf,p['indices']).ravel();t=get(ref,rb,q['indices']).ravel();assert len(f)==len(t) and p['material']==q['material']
 attr=p['attributes'];orig={k:get(g,buf,i) for k,i in attr.items()}
 replay=get(ref,rb,q['attributes']['POSITION'])[t]
 error=np.max(abs(replay-orig['POSITION'][f]));assert error<.00001,(p['material'],error)
 newuv=get(ref,rb,q['attributes']['TEXCOORD_0'])[t]
 changed=np.max(abs(newuv-orig['TEXCOORD_0'][f]),axis=1)>1e-6
 audit.append(dict(material=p['material'],changed_corners=int(sum(changed)),triangles=len(f)//3))
 if not changed.any():continue
 keys=np.column_stack((f,newuv));uniq,inv=np.unique(keys,axis=0,return_inverse=True);ids=uniq[:,0].astype(int);inv=inv.ravel()
 for k,idx in list(attr.items()):
  v=uniq[:,1:].astype('<f4') if k=='TEXCOORD_0' else orig[k][ids]
  if k!='TEXCOORD_0':assert np.array_equal(v[inv],orig[k][f]),k
  attr[k]=put(v,idx)
 dt='<u2' if len(ids)<65536 else '<u4';p['indices']=put(inv.astype(dt).reshape(-1,1),p['indices'],5123 if dt=='<u2' else 5125)
# Only the baked donor collar color atlas additionally needs its corrected neighboring UVs.
for i,im in enumerate(ref['images']):
 if im.get('name')=='Donor local photographed skin transition':
  assert g['images'][i].get('name')==im['name']
  v=ref['bufferViews'][im['bufferView']];start=v.get('byteOffset',0);g['images'][i]['bufferView']=block(rb[start:start+v['byteLength']])
g['buffers'][0]['byteLength']=len(buf);j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);buf.extend(b'\0'*(-len(buf)%4))
dst=Path('Cecil1-Body-Skin.glb');dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print(audit);Path('Body-Skin-QA.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),export_sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),body_materials=audit,head_and_rig='Original approved data preserved',body_geometry='All expanded donor triangle positions, normals, joints and weights bit-identical'),indent=2))
