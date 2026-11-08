#!/usr/bin/env python3
"""Bake exact owner's DAZ G8F Base skin UDIM tiles into one A17/A14-friendly 7168x1024 atlas."""
import zipfile,json,hashlib,pathlib,datetime,io
from PIL import Image
ZIP='/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip'
OUT=pathlib.Path('/tmp/gen8/G8F_DAZ_DIFFUSE_MOBILE_ATLAS.jpg')
z=zipfile.ZipFile(ZIP)
base='Content/Runtime/Textures/DAZ/Characters/Genesis8/FemaleBase/'
tile_names={
  1001:'G8FBaseFaceMapD_1001.jpg',
  1002:'G8FBaseTorsoMapD_1002.jpg',
  1003:'G8FBaseLegsMapD_1003.jpg',
  1004:'G8FBaseArmsMapD_1004.jpg',
  1005:'G8FBaseMouthMapD_1005.jpg',
  # Eye topology uses U=5.x, while cornea/moisture uses U=6.x; DAZ source
  # includes Eyes01_1007.jpg. Copy eye color image to both tiles to preserve both.
  1006:'G8FBaseEyes01_1007.jpg',
  1007:'G8FBaseEyes01_1007.jpg'
}
N=1024
atlas=Image.new('RGB',(7*N,N),(221,181,172))
tile_meta=[]
for i,(tile,name) in enumerate(tile_names.items()):
    data=z.read(base+name)
    im=Image.open(io.BytesIO(data)).convert('RGB')
    original=im.size
    im=im.resize((N,N),Image.Resampling.LANCZOS)
    atlas.paste(im,(N*i,0))
    tile_meta.append({'tile':tile,'texture':name,'source_resolution':original,'original_sha256':hashlib.sha256(data).hexdigest()})
atlas.save(OUT,format='JPEG',quality=93,subsampling=0,optimize=True)
report={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'atlas_file':OUT.name,'atlas_resolution':[atlas.width,atlas.height],
 'atlas_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),
 'atlas_tiles':tile_meta,'uv_mapping':'DAZ Base Female original U / 7.0, V unchanged; 7 horizontal tiles',
 'source':'Owner-owned private Gen8 release: authentic DAZ base diffuse maps',
 'purpose':'Contiguous texture across cross-UDIM skin seam triangles; mobile width below 8192'}
p=pathlib.Path('Character-Vault/Genesis8-NewGirl/V4/ATLAS_MANIFEST.json')
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(report,indent=2))
print('Wrote',OUT,'size_bytes',OUT.stat().st_size,'resolution',atlas.size)
