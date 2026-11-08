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
# Per-material corner audit: identify unexpected UDIM tiles at seams.
nativeuv=next(u for u in uv_info if u['path']=='Content/data/DAZ 3D/Genesis 8/Female/UV Sets/DAZ 3D/Base/Base Female.dsf')
uvraw=parse(nativeuv['path'])['uv_set_library'][0]
values=uvraw['uvs']['values']
overrides={(int(a),int(b)):int(c) for a,b,c in uvraw['polygon_vertex_indices']}
groups=material_groups['values']
tiles={'Face':0,'Lips':0,'Ears':0,'EyeSocket':0,'Torso':1,'Legs':2,'Toenails':2,'Arms':3,'Fingernails':3,'Mouth':4,'Teeth':4,'Pupils':6,'Irises':6,'Sclera':6,'Cornea':6,'EyeMoisture':6}
uv_stats={}
for idx,poly in enumerate(g['polylist']['values']):
    name=groups[poly[1]]
    stat=uv_stats.setdefault(name,{'loop_count':0,'outside_expected':0,'observed_u_tiles':{},'observed_v_tiles':{},'outside_examples':[]})
    for corner,vi in enumerate(poly[2:]):
        ui=overrides.get((idx,corner),vi)
        u,v=values[ui]
        t=int(u//1)
        vt=int(v//1)
        stat['observed_u_tiles'][str(t)]=stat['observed_u_tiles'].get(str(t),0)+1
        stat['observed_v_tiles'][str(vt)]=stat['observed_v_tiles'].get(str(vt),0)+1
        stat['loop_count']+=1
        if not 0<=u-tiles[name]<=1 or not 0<=v<=1:
            stat['outside_expected']+=1
            if len(stat['outside_examples'])<12:
                stat['outside_examples'].append({'polygon':idx,'corner':corner,'vertex':vi,'u':u,'v':v,'expected_tile':tiles[name]})
report['per_group_uv_stats']=uv_stats

p=pathlib.Path('Character-Vault/Genesis8-NewGirl/MATERIAL_AUDIT.json')
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(report,indent=2))
print('Inventory: UV files',len(uv_sets),'textures',len(tex),'material files',len(mats), 'groups',len(material_groups['values']))
