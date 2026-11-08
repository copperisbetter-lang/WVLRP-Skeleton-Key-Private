#!/usr/bin/env python3
"""Safely audit the user's authentic Genesis 8 asset bundle; no model edits."""
import json,zipfile,gzip,re,datetime,pathlib
src='/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip'
z=zipfile.ZipFile(src)
files=z.namelist()
def parse(path):
    b=z.read(path)
    try:
        if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
        return json.loads(b)
    except Exception as e:return {'error':str(e)}
geo_path='Content/data/DAZ 3D/Genesis 8/Female/Genesis8Female.dsf'
g=parse(geo_path)['geometry_library'][0]
material_groups=g['polygon_material_groups']
uv_sets=[x for x in files if re.search(r'/UV Sets/.*\.dsf$',x,re.I) and '/Genesis 8/Female/' in x]
uv_info=[]
for path in uv_sets[:20]:
    d=parse(path)
    entries=d.get('uv_set_library',[])
    if not isinstance(entries,list):entries=[]
    uv_info.append({'path':path,'keys':list(d.keys()),'entries':[{'id':e.get('id'),'uvs_count':e.get('uvs',{}).get('count'),'uvs_sample':e.get('uvs',{}).get('values',[])[:4],'polygon_vertex_indices':e.get('polygon_vertex_indices',{}).get('count') if isinstance(e.get('polygon_vertex_indices',{}),dict) else len(e.get('polygon_vertex_indices',[])),'pvi_sample':(e.get('polygon_vertex_indices',{}).get('values',[]) if isinstance(e.get('polygon_vertex_indices',{}),dict) else e.get('polygon_vertex_indices',[]))[:6],'keys':list(e.keys())} for e in entries[:3]]})
tex=[x for x in files if '/runtime/textures/' in x.lower() and x.lower().endswith(('.jpg','.jpeg','.png','.tif','.tiff'))]
mats=[x for x in files if re.search(r'^Content/People/Genesis 8 Female/Materials/.*\.duf$',x,re.I)]
othermats=[x for x in files if x.lower().endswith('.duf') and any(t in x.lower() for t in ('base mat','simple mat','skin','eyes','eyelashes','basic female'))]
presets=[]
for path in (mats+othermats)[:35]:
    d=parse(path)
    ml=d.get('material_library',[])
    presets.append({'path':path,'keys':list(d.keys()),'material_count':len(ml) if isinstance(ml,list) else None,'material_sample':[{'id':m.get('id'),'url':m.get('url'),'channels':list(m.keys()),'diffuse':str(m.get('diffuse',{}))[:280]} for m in ml[:4]] if isinstance(ml,list) else [],'scene_materials':len(d.get('scene',{}).get('materials',[])) if isinstance(d.get('scene',{}).get('materials',[]),list) else None,'scene_material_example':str(d.get('scene',{}).get('materials',[]))[:900]})
report={'audited_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'uv_default':g.get('default_uv_set'),'geo_group_count':len(material_groups['values']),'geo_groups':material_groups['values'],'geo_first_poly':g['polylist']['values'][:4],'uv_sets':uv_info,'texture_total':len(tex),'texture_paths':[{'path':s,'size':z.getinfo(s).file_size} for s in tex[:240]],'material_presets':presets}
p=pathlib.Path('Character-Vault/Genesis8-NewGirl/MATERIAL_AUDIT.json')
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(report,indent=2))
print('Inventory: UV files',len(uv_sets),'textures',len(tex),'material files',len(mats), 'groups',len(material_groups['values']))
