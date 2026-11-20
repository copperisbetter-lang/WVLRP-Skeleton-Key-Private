from pathlib import Path
# Build a faithful sidecar containing native per-corner UVs through the already
# approved subdivision and clipping steps. The delivery uses only UVs and maps.
def trace(s):
 a=s.index('def refine(')
 s=s[:a]+'''class FaceList(list):
 def __init__(self):
  super().__init__();self.uv=[]
 def append(self,face):
  super().append(face);self.uv.append([self.lookup[i] for i in face])
 def extend(self,faces):
  for f in faces:self.append(f)
def assign_corners(p,newuv):
 fs=faces(p).astype(int); uv0=attr(p,'TEXCOORD_0')
 assert newuv.shape==(*fs.shape,2)
 # Split texture vertices only where two adjoining DAZ faces request different UVs.
 keys=np.column_stack((fs.ravel(),newuv.reshape(-1,2).astype(np.float32)))
 uniq,inv=np.unique(keys,axis=0,return_inverse=True)
 for k,a in list(p['attributes'].items()):
  v=uniq[:,1:] if k=='TEXCOORD_0' else arr(a)[uniq[:,0].astype(int)]
  p['attributes'][k]=append_access(v,'VEC'+str(v.shape[1]),5123 if k=='JOINTS_0' else 5126)
 p['indices']=append_access(inv.reshape(-1,1),'SCALAR',5123 if len(uniq)<65536 else 5125)
'''+s[a:]
 s=s.replace('def refine(P,F,attrs):','def refine(P,F,attrs,UV):')
 s=s.replace('  result=[]\n  for a,b,c in F:', '  result=FaceList()\n  for parent,(a,b,c) in enumerate(F):\n   result.lookup=dict(zip((a,b,c),UV[parent]))')
 s=s.replace('   z=sum(x is not None for x in span)','   for i,mid_idx in enumerate(span):\n    if mid_idx is not None:result.lookup[mid_idx]=(UV[parent,i]+UV[parent,(i+1)%3])*.5\n   z=sum(x is not None for x in span)')
 s=s.replace('F=np.array(result)','F=np.array(result);UV=np.array(result.uv)').replace('return P,F,attrs\n','return P,F,attrs,UV\n')
 s=s.replace(' if S.max()<-.15:continue',' UV=np.load("correct-"+str(p["material"])+".npy")\n if S.max()<-.15:\n  assign_corners(p,UV);continue')
 s=s.replace('P,F0,attrs=refine(P,F0,attrs)','P,F0,attrs,UV=refine(P,F0,attrs,UV)')
 s=s.replace(' facesout=[]; eye=np.eye(3)\n for ids in F0:',' facesout=FaceList(); eye=np.eye(3)\n for fi,ids in enumerate(F0):\n  uvface=UV[fi];facesout.lookup=dict(zip(ids,uvface))')
 s=s.replace('poly.append((k,t,w));cutpositions.append(v2)','facesout.lookup[k]=w@uvface;poly.append((k,t,w));cutpositions.append(v2)')
 s=s.replace('boundary.append(add(make(ids,w,v,t,1,v2)));cutpositions.append(v2)','new=add(make(ids,w,v,t,1,v2));facesout.lookup[new]=w@uvface;boundary.append(new);cutpositions.append(v2)')
 s=s.replace("center=add(values)","center=add(values);facesout.lookup[center]=np.mean([facesout.lookup[k] for k in boundary],axis=0)")
 s=s.replace(' facesout=np.array(facesout);',' newuv=np.array(facesout.uv);facesout=np.array(facesout);')
 s=s.replace(" p['indices']=append_access(inv2.reshape(-1,1),'SCALAR',5123)"," p['indices']=append_access(inv2.reshape(-1,1),'SCALAR',5123)\n assign_corners(p,newuv)")
 return s
if __name__=='__main__':
 import sys
 Path('mapped.py').write_text(trace(Path(sys.argv[1]).read_text()))
