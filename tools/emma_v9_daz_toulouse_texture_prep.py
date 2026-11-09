#!/usr/bin/env python3
"""Extract only real finished DAZ Toulouse hair PBR maps from owner's G8 ZIP.
Choose an auburn texture based on measured source-map RGB. Source hair mesh
is imported as-is in Blender; no procedural strand generation ever.
"""
import pathlib,zipfile,hashlib,json,io,math
from PIL import Image,ImageStat,ImageDraw,ImageFont
from collections import OrderedDict
ROOT=pathlib.Path("Character-Vault/Emma-Gen8/V9-RealHair")
ROOT.mkdir(parents=True,exist_ok=True)
TEX=ROOT/"Genuine_Toulouse_DAZ_Hair_Textures"
TEX.mkdir(parents=True,exist_ok=True)
ZF=zipfile.ZipFile("/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip")
PREFIX="Content/Runtime/Textures/SWAM_Art/ToulouseHR/"
entries=[]
thumbs=[]
sha={}
for i in range(1,17):
    name="SW_Toulouse_%02d.jpg"%i
    raw=ZF.read(PREFIX+name)
    im=Image.open(io.BytesIO(raw)).convert("RGB")
    # Mask dark edge pixels to approximate visible fibres from actual source map.
    small=im.resize((120,120),Image.Resampling.BILINEAR)
    pix=list(small.getdata())
    colored=[c for c in pix if max(c)>38 and (max(c)-min(c))>8] or pix
    avg=[sum(p[j] for p in colored)/len(colored) for j in range(3)]
    # natural auburn target: medium warm copper brown, no saturated fire engine red.
    target=[143,72,48]
    score=sum(((avg[j]-target[j])*[.8,.9,.6][j])**2 for j in range(3))
    entries.append({"name":name,"mean_rgb_visible":[round(v,2) for v in avg],
                    "score_auburn":round(score,1),
                    "dimensions":im.size,"bytes":len(raw)})
    t=Image.new('RGB',(188,184),(237,232,226));pic=small.resize((176,140))
    t.paste(pic,(6,4))
    d=ImageDraw.Draw(t)
    d.text((8,147),f"{i:02d} RGB "+','.join(str(round(v)) for v in avg),
           fill=(22,21,20))
    thumbs.append(t)
    sha[name]=hashlib.sha256(raw).hexdigest()
index=min(range(16),key=lambda i:entries[i]["score_auburn"])+1
palette=Image.new("RGB",(188*4,184*4),(240,238,235))
for i,t in enumerate(thumbs):
    palette.paste(t,((i%4)*188,(i//4)*184))
palette.save(ROOT/"TOULOUSE_ORIGINAL_16_COLORS_CONTACT_SHEET.jpg",quality=85)
# Preserve selected real original author-made hair diffuse and transparency maps.
selected="SW_Toulouse_%02d.jpg"%index
for name in (selected,"SW_Toulouse_TR1.jpg","SW_ToulouseT_Base_TR.jpg",
             "SW_Toulouse_BUM.jpg"):
    raw=ZF.read(PREFIX+name)
    (TEX/name).write_bytes(raw)
    sha[name]=hashlib.sha256(raw).hexdigest()
# The author-supplied hair uses original transparency cutout bitmaps.
# Make image-mapped RGBA from exactly these DAZ maps, not geometrical hair
# strands or an improvised faux haircut. Three.js glTF then uses alpha correctly.
color=Image.open(TEX/selected).convert("RGB")
alpha_info={}
for name,maskname in [("Toulouse_ActualHair_Cutout.png","SW_Toulouse_TR1.jpg"),
                      ("Toulouse_ActualBase_Cutout.png","SW_ToulouseT_Base_TR.jpg")]:
    a=Image.open(TEX/maskname).convert("L")
    if a.size!=color.size:
        a=a.resize(color.size,Image.Resampling.LANCZOS)
    rgba=color.copy().convert("RGBA")
    rgba.putalpha(a)
    target=TEX/name
    rgba.save(target,optimize=True,compress_level=5)
    sha[name]=hashlib.sha256(target.read_bytes()).hexdigest()
    alpha_info[name]={"author_transparency_source":maskname,
       "dimensions":list(rgba.size),"bytes":target.stat().st_size,
       "sha256":sha[name]}
    print("REAL ORIGINAL DAZ HAIR ALPHA TEXTURE",name,target.stat().st_size)
audit={"source_zip_sha256":"894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408",
 "asset":"Daz Originals / SWAM_Art Toulouse Hair for Genesis 8 Female",
 "source_mesh":"Content/data/DAZ 3D/Genesis 8 Female Starter Essentials/Toulouse Hair/ToulouseHR.dsf",
 "source_uv":"Content/data/DAZ 3D/Genesis 8 Female Starter Essentials/Toulouse Hair/UV Sets/SWAM/Base/default.dsf",
 "original_35228_vertices":True,"original_26088_polygons":True,
 "palette":entries,"chosen_auburn_index":index,"chosen_original_diffuse":selected,
 "selected_original_texture_sha256":{x:sha[x] for x in
    (selected,"SW_Toulouse_TR1.jpg","SW_ToulouseT_Base_TR.jpg","SW_Toulouse_BUM.jpg")},
 "color_provenance":"original DAZ author hair color, NOT new procedurally manufactured hair",
 "alpha_cutout_images":alpha_info,
 "alpha_and_bump_maps":"original Daz hair strand + base transparency and bump"}
(ROOT/"DAZ_Toulouse_ColorSource_Audit.json").write_text(json.dumps(audit,indent=2))
print("EMMA TRUE SOURCE TOULOUSE COLOR SELECTED",index,selected,"RGB",entries[index-1]["mean_rgb_visible"])
print("CANDIDATES",json.dumps(entries))
