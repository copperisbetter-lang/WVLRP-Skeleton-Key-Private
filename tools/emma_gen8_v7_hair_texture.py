#!/usr/bin/env python3
"""Original subtle auburn comb-fibre color map for a real custom-haired mesh.
This is NOT a garment or a body texture. Stored as separate copyright-original
hair-map texture in private Emma V7. Thin fibres + broad copper variation.
"""
from pathlib import Path
import numpy as np
from PIL import Image
path=Path("Character-Vault/Emma-Gen8/V7/AUBURN_FIBRE_TEXTURE.png")
path.parent.mkdir(parents=True,exist_ok=True)
W=1536;H=768
rng=np.random.default_rng(6110819)
u=np.arange(W,dtype=np.float32)/W
v=np.arange(H,dtype=np.float32)/H
U=u[None,:]
V=v[:,None]
phase=.9*np.sin(V*15.3)+.27*np.cos(V*31.1)
# Three scales of irregular real-ish auburn fibers, no high-contrast bands.
fibre=(
    .080*np.sin(2*np.pi*238*U+phase)+
    .039*np.sin(2*np.pi*495*U-.6*phase)+
    .025*np.sin(2*np.pi*751*U+1.4*phase)+
    .038*np.sin(2*np.pi*26*U+.25*phase)+
    .033*np.cos(2*np.pi*6*U-.12*phase)
)
fine=rng.normal(0,.010,size=(H,W)).astype(np.float32)
shine=.030*np.cos(2*np.pi*(U*2.3+V*.15))
n=fibre+fine+shine
# Warm auburn, darker root, copper glints, not vivid plastic red.
rootshade=-.06*np.minimum(1,V*1.2)
r=np.clip((87+160*n+35*rootshade),32,150)
g=np.clip((37+78*n+15*rootshade),12,82)
b=np.clip((24+43*n+7*rootshade),8,58)
rgb=np.stack([r,g,b],axis=2).astype(np.uint8)
Image.fromarray(rgb,"RGB").save(path,optimize=True,compress_level=5)
print("EMMA_V7_AUBURN_REAL_FIBRE_TEXTURE",path,path.stat().st_size)
