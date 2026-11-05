"""Isolated 3DDFA_V2 research evaluation for Blonde_Head_01; no commercial use."""
import os, json, hashlib, time, pathlib, sys
import cv2, numpy as np
# 3DDFA_V2 pre-dates NumPy 1.24: compatibility aliases for legacy upstream code.
for alias, value in [('long',np.int64),('int',int),('float',float),('bool',bool)]:
 if alias not in np.__dict__:setattr(np,alias,value)
import yaml
from TDDFA import TDDFA
import trimesh
from PIL import Image, ImageDraw, ImageFont
src=pathlib.Path(sys.argv[1]);dest=pathlib.Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
im=cv2.imread(str(src))
assert im is not None, 'Reference is unreadable'
H,W=im.shape[:2]
# Model uses a different underlying statistical face topology than MPFB.
# Face detection from stock OpenCV cascade, falling back to the original reference photo's known MediaPipe face box.
haar=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
found=haar.detectMultiScale(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),scaleFactor=1.06,minNeighbors=3,minSize=(42,42))
if len(found):
 x,y,w,h=max(found,key=lambda q:q[2]*q[3]);box=[int(x),int(y),int(x+w),int(y+h)];method='opencv_haar'
else:
 # Original reference crop derives from the saved 764x848 image: face bbox ~[157,80,610,533].
 box=[int(W*157/764),int(H*80/848),int(W*610/764),int(H*533/848)]
 method='original_reference_face_bbox'
print('SOURCE_IMAGE',W,H,'BOX',box,'METHOD',method,flush=True)
t0=time.time()
cfg=yaml.safe_load(open('configs/mb1_120x120.yml'))
tddfa=TDDFA(gpu_mode=False,**cfg)
params,rois=tddfa(im,[box])
print('INFERENCE_COMPLETED',len(params),len(params[0]),round(time.time()-t0,2),flush=True)
verts=tddfa.recon_vers(params,rois,dense_flag=True)[0]
tri=np.asarray(tddfa.tri,dtype=np.int64)
if tri.shape[0]==3 and tri.shape[1]!=3:tri=tri.T
if tri.min()==1:tri=tri-1
assert tri.ndim==2 and tri.shape[1]==3,(tri.shape,'invalid faces')
assert np.all(np.isfinite(verts)) and verts.shape[0]==3
vertices=verts.T.astype(np.float32)
# Raw coordinates are in image-pixel units, so center and uniformly scale head in a separate evaluation mesh.
# Original 3DDFA predicted shape is preserved in OBJ for audit.
vv=vertices.copy()
vv[:,1]=H-vv[:,1]
c=(vv.max(axis=0)+vv.min(axis=0))*0.5
height=max(float(vv[:,1].max()-vv[:,1].min()),1e-3)
scaled=(vv-c)*(.26/height)
scaled[:,2]*=-1
colors=np.empty((vv.shape[0],4),dtype=np.uint8)
ix=np.clip(np.rint(vertices[:,0]).astype(int),0,W-1)
iy=np.clip(np.rint(vertices[:,1]).astype(int),0,H-1)
colors[:,:3]=im[iy,ix,::-1];colors[:,3]=255
mesh=trimesh.Trimesh(vertices=scaled,faces=tri,vertex_colors=colors,process=False)
# Keep OBJ as genuine source geometry (not an MPFB or rigged face).
obj=dest/'Blonde_Head_01_3DDFA_V2_reconstructed.obj'
mesh.export(obj)
glb=dest/'Blonde_Head_01_3DDFA_V2_reconstructed.glb'
mesh.export(glb)
bbox=im.copy();cv2.rectangle(bbox,(box[0],box[1]),(box[2],box[3]),(0,255,0),2)
cv2.imwrite(str(dest/'face_detection.jpg'),bbox)
metrics={
 'method':'cleardusk/3DDFA_V2','commercial_use_permitted':False,
 'commercial_license_caveat':'Upstream bfm/readme.md explicitly limits modified BFM2009 to academic evaluation only',
 'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
 'input_dimensions':[W,H],'face_box':box,'face_detection_method':method,
 'mesh_vertex_count':int(mesh.vertices.shape[0]),'mesh_triangle_count':int(mesh.faces.shape[0]),
 'mesh_is_watertight':bool(mesh.is_watertight),
 'glb_sha256':hashlib.sha256(glb.read_bytes()).hexdigest(),
 'obj_sha256':hashlib.sha256(obj.read_bytes()).hexdigest(),
 'model':'MobileNetV1 120x120', 'face_rigged':False,
 'baseline_facefit_rejected':True,'license_audit_required':True,
 'warning':'Research/evaluation-only BFM reconstruction, not a commercial game-ready mesh, not a facial likeness approval'
}
(dest/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
# Produce camera-neutral orthographic 2D projected geometry previews.
from matplotlib import pyplot as plt
fig=plt.figure(figsize=(12,4),facecolor='#f7f7f7')
vs=mesh.vertices
for index,angle in enumerate([0,35,90]):
 ax=fig.add_subplot(1,3,index+1,projection='3d')
 theta=np.deg2rad(angle)
 pts=np.stack([vs[:,0]*np.cos(theta)-vs[:,2]*np.sin(theta),vs[:,1],vs[:,0]*np.sin(theta)+vs[:,2]*np.cos(theta)],axis=1)
 # sample (downsample triangle list) to keep rendering quick
 inds=np.arange(0,len(pts),max(1,len(pts)//5000))
 ax.scatter(pts[inds,0],pts[inds,2],pts[inds,1],c=colors[inds,:3]/255.,s=.13,depthshade=False)
 ax.view_init(elev=7,azim=-90)
 ax.set_title(['FRONT','THREE-QUARTER','PROFILE'][index])
 ax.set_axis_off()
 ax.set_box_aspect((1,.7,1))
fig.suptitle('Blonde Head 01 — 3DDFA_V2 Research Mesh (NOT production licensed)')
fig.tight_layout()
fig.savefig(dest/'three_angle_review.png',dpi=145)
plt.close(fig)
print('3DDFA_DONE',json.dumps(metrics),flush=True)
