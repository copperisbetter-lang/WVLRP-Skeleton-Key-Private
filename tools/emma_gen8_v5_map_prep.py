#!/usr/bin/env python3
"""Precompute original owner-supplied DAZ Genesis 8 skin PBR maps in system Python.

Blender's standalone Python has no system Pillow installation. Do this image
math OUTSIDE Blender, keeping the exact original owner texture sources.
"""
import pathlib,zipfile,hashlib,io,json
import numpy as np
from PIL import Image
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V5")
original_dir=ROOT/"DAZ_ORIGINAL_SKIN_MAPS"
derived_dir=ROOT/"PBR_DERIVED_MAPS"
original_dir.mkdir(parents=True,exist_ok=True)
derived_dir.mkdir(parents=True,exist_ok=True)
ZIP="/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip"
zf=zipfile.ZipFile(ZIP)
SRC="Content/Runtime/Textures/DAZ/Characters/Genesis8/FemaleBase/"
regions={"Face":("G8FBaseFaceMap",1001),
         "Torso":("G8FBaseTorsoMap",1002),
         "Arms":("G8FBaseArmsMap",1004),
         "Legs":("G8FBaseLegsMap",1003)}
sha={}
for region,(prefix,tile) in regions.items():
    values={}
    for variant in ("B","S","SSS"):
        name=f"{prefix}{variant}_{tile}.jpg"
        raw=zf.read(SRC+name)
        (original_dir/name).write_bytes(raw)
        sha[name]=hashlib.sha256(raw).hexdigest()
        values[variant]=raw
    height=Image.open(io.BytesIO(values["B"])).convert("L")
    if max(height.size)>1536:
        k=1536/max(height.size)
        height=height.resize((round(height.width*k),round(height.height*k)),Image.Resampling.LANCZOS)
    h=np.asarray(height,dtype=np.float32)/255.
    dy,dx=np.gradient(h)
    nx=-dx*2.4
    ny=-dy*2.4
    nz=np.ones_like(h)
    mag=np.sqrt(nx*nx+ny*ny+nz*nz)
    channels=np.stack((nx/mag,ny/mag,nz/mag),axis=2)
    rgb=(np.clip((channels*.5+.5)*255,0,255)).astype("uint8")
    out=derived_dir/f"EmmaG8_{region}_SourceHeightDerivedNormal.png"
    Image.fromarray(rgb,"RGB").save(out,optimize=True,compress_level=6)
    print(region,"normal",out.stat().st_size)
    del channels,rgb
    spec=Image.open(io.BytesIO(values["S"])).convert("L")
    if max(spec.size)>1536:
        k=1536/max(spec.size)
        spec=spec.resize((round(spec.width*k),round(spec.height*k)),Image.Resampling.LANCZOS)
    v=np.asarray(spec,dtype=np.float32)/255.
    rough=np.clip(.61-(v-.45)*.17,.47,.71)
    rout=derived_dir/f"EmmaG8_{region}_RealSpecDerivedRoughness.png"
    Image.fromarray((rough*255).astype("uint8"),"L").save(rout,optimize=True,compress_level=6)
    print(region,"roughness",rout.stat().st_size)
(ROOT/"MAP_PREP_REPORT.json").write_text(json.dumps({
 "original_source":"Owner verified Gen8 499551838-byte ZIP",
 "source_sha256":"894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408",
 "authentic_image_sha256":sha,
 "regions":list(regions),
 "derived_normal_count":4,"derived_roughness_count":4,
 "character_geometry_unchanged":True
},indent=2))
print("EMMA G8 V5 SOURCE PBR MAP PREP COMPLETE: 12 authentic maps + 8 derived maps")
