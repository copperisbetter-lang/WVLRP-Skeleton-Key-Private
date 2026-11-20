import sys,numpy as np,json
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
from pathlib import Path
exec(Path('checkpoint020_fit_verified_cap.py').read_text().split('from scipy import sparse')[0])
ref=json.load(open('uv.json'));geo=json.load(open('geo.json'))
U=np.array(ref['uvs']['values']);U[:,1]=1-U[:,1];tree=cKDTree(U);POLY=geo['polylist']['values'];mapuv={(f,v):k for f,v,k in ref['polygon_vertex_indices']}
import itertools
src_by_uv=defaultdict(set)
for i in range(ref['vertex_count']):src_by_uv[i].add(i)
for f,v,k in ref['polygon_vertex_indices']:src_by_uv[k].add(v)
byvert=defaultdict(set)
for i,p in enumerate(POLY):
 for v in p[2:]:byvert[v].add(i)
offsets=[None,4,4,2,3,0,1]
for p in body:
 m=p['material'];uv=arr(p['attributes']['TEXCOORD_0']).astype(float);of=offsets[m];ids=tree.query_ball_point(uv+[of,0],r=.000003)
 srcids=[set().union(*(src_by_uv[k] for k in ks)) for ks in ids]
 faceids=[set().union(*(byvert[q] for q in vs)) for vs in srcids]
 ff=faces(p);out=uv[ff].copy();stats=Counter();changed=0
 for i,f in enumerate(ff):
  match=set.intersection(*(faceids[k] for k in f))
  if len(match)!=1:stats['unmatched']+=1;continue
  fi=next(iter(match));polygon=POLY[fi];stats[polygon[1]]+=1
  for j,k in enumerate(f):
   vid,=srcids[k]&set(polygon[2:]);tid=mapuv.get((fi,vid),vid);out[i,j]=U[tid]-[of,0]
  if np.abs(out[i]-uv[f]).max()>1e-5:changed+=1
 print('MATCH',m,stats,'changed triangles',changed,'bad final U',sum((out[:,:,0].min(1)<0)|(out[:,:,0].max(1)>1)))
 np.save('correct-'+str(m)+'.npy',out)
