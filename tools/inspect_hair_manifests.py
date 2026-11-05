import pathlib, zipfile, json, io
base=pathlib.Path('/tmp/hair-deep')
reports=pathlib.Path('reports'); reports.mkdir(exist_ok=True)
packs=['mh_asi1.mhpkg','asi13.mhpkg','asi19.mhpkg','gb_saltrylong.mhpkg','hair_f_ponytail_messywavy_01.mhpkg']
out=['# Hair files — MetaHuman packaging details','','This is static manifest and file-list inspection. No Unreal assets are executed or unpacked into a game.','']
structured={}
for name in packs:
    f=base/name
    print('PARSE',name)
    with zipfile.ZipFile(f) as z:
        docs={}
        for target in ('Manifest.json','FileList.json'):
            try:
                b=z.read(target)
                docs[target]=json.loads(b.decode('utf-8-sig',errors='replace'))
            except Exception as e:docs[target]={'error':str(e)}
        out += ['## '+name,'','\x60Manifest.json\x60','', '\x60\x60\x60json',json.dumps(docs['Manifest.json'],indent=2,ensure_ascii=False)[:13000],'\x60\x60\x60','','\x60FileList.json\x60','', '\x60\x60\x60json',json.dumps(docs['FileList.json'],indent=2,ensure_ascii=False)[:11000],'\x60\x60\x60','']
        structured[name]=docs
p=base/'pocolov-hair-06.zip'
print('PARSE',p.name)
with zipfile.ZipFile(p) as z:
    nested=z.read('source/Pocolov Hair 06.zip')
with zipfile.ZipFile(io.BytesIO(nested)) as n:
    entries=[{'name':x.filename,'size':x.file_size} for x in n.infolist()]
    out+=['## Pocolov nested hairstyle ZIP','','Embedded files:', '']
    out.extend('- '+x['name']+ ' ('+str(x['size'])+' bytes)' for x in entries[:120])
    structured['pocolov-nested']=entries
(reports/'hair-package-manifests.md').write_text('\n'.join(out)+'\n')
(reports/'hair-package-manifests.json').write_text(json.dumps(structured,indent=2,ensure_ascii=False)+'\n')
print('DONE',len(packs),'MetaHuman packages, nested pocolov members',len(structured['pocolov-nested']))
