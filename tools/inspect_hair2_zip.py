import zipfile, pathlib, json, hashlib, collections, re
root=pathlib.Path('/tmp/hair2/hair_f_ponytail_messy_wavy_01.zip')
expected='33ad4f0ae86fb8231657978f28843eda47b9c5915f9d391568c47a61d4d14929'
sha=hashlib.sha256(root.read_bytes()).hexdigest()
assert sha==expected, 'SHA256 mismatch'
r={'filename':root.name,'bytes':root.stat().st_size,'sha256':sha,'is_zip':zipfile.is_zipfile(root)}
assert r['is_zip'], 'Not valid ZIP'
files=[]; docs=[]; exts=collections.Counter()
with zipfile.ZipFile(root) as z:
 for item in z.infolist():
  if item.is_dir(): continue
  name=item.filename
  ext=pathlib.PurePosixPath(name).suffix.lower()
  exts[ext or '(none)']+=1
  files.append({'name':name,'size':item.file_size,'compressed':item.compress_size,'extension':ext})
  if re.search('license|licence|readme|attribution|credits|eula|terms',name,re.I) and item.file_size<250000 and ext in ('.md','.txt','.json','.html'):
   try:docs.append({'name':name,'preview':z.read(item).decode('utf-8',errors='replace')[:6000]})
   except Exception as e:docs.append({'name':name,'error':str(e)})
r.update({'count':len(files),'extensions':dict(exts),'uncompressed':sum(x['size'] for x in files),'entries':files,'documentation':docs})
r['models']=[x for x in files if x['extension'] in ('.fbx','.obj','.glb','.gltf','.abc','.blend','.uasset','.usd','.usdz')]
r['textures']=[x for x in files if x['extension'] in ('.png','.tga','.jpg','.jpeg','.exr','.webp')]
out=pathlib.Path('reports/hair2');out.mkdir(parents=True,exist_ok=True)
(out/'hair2-inventory.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
lines=['# Hair2 archive checked','',root.name,'SHA256: '+sha,'Files: '+str(r['count']),'Extensions: '+str(r['extensions']),'','## Model files']
lines += ['- '+x['name']+' ('+str(x['size'])+' bytes)' for x in r['models']]
lines += ['','## Textures']
lines += ['- '+x['name'] for x in r['textures']]
lines += ['','## Docs']
lines += [x['name']+'\n'+x.get('preview','') for x in docs] if docs else ['None found']
(out/'hair2-inventory.md').write_text('\n'.join(lines)+'\n')
print('HAIR2_RESULT',json.dumps({'file_count':r['count'],'extensions':r['extensions'],'models':r['models'],'textures':r['textures'][:70],'documentation':docs},ensure_ascii=False)[:28000])
