import pathlib, subprocess, json, collections, struct, zipfile, re
root=pathlib.Path('/tmp/hair-inspection')
outdir=pathlib.Path('reports')
outdir.mkdir(exist_ok=True)
names=['gb_saltrylong.mhpkg','hair_f_ponytail_messywavy_01.mhpkg','hair_textures.zip','pocolov-hair-06.zip','realistic_brown_3d_hair__game_ready.glb','blender_file.zip']
report=['# Hair files — priority asset inventory','','Checked only owned GitHub release assets from tag Hair. Archive files were listed but not executed. Blender meshes not yet fitted to our characters.','']
json_results={}
for name in names:
    p=root/name
    if not p.exists():
        report += ['## '+name,'','MISSING: asset was not retrieved','']
        continue
    print('CHECKING',name,p.stat().st_size)
    entry={'name':name,'bytes':p.stat().st_size,'magic':p.open('rb').read(16).hex()}
    report += ['## '+name,'',f'Size: {p.stat().st_size:,} bytes']
    if name.endswith('.glb'):
        raw=p.read_bytes()
        if len(raw)>=20 and raw[:4]==b'glTF':
            magic,version,length=struct.unpack_from('<4sII',raw,0)
            n,t=struct.unpack_from('<I4s',raw,12)
            if t==b'JSON':
                doc=json.loads(raw[20:20+n].decode('utf-8'))
                skins=doc.get('skins',[]); meshes=doc.get('meshes',[]); nodes=doc.get('nodes',[]); mats=doc.get('materials',[])
                prims=[]
                for m in meshes:
                    for pr in m.get('primitives',[]):
                        ac=doc.get('accessors',[])
                        idx=pr.get('indices')
                        pos=pr.get('attributes',{}).get('POSITION')
                        prims.append({'vertices':ac[pos]['count'] if pos is not None else None,'indices':ac[idx]['count'] if idx is not None else None,'material':mats[pr['material']].get('name','') if 'material' in pr else None})
                entry.update({'format':'glb','generator':doc.get('asset',{}).get('generator'),'meshes':len(meshes),'skins':len(skins),'animations':len(doc.get('animations',[])),'materials':[x.get('name','') for x in mats],'node_names':[x.get('name','') for x in nodes][:100],'primitives':prims,'skin_bones':[len(s.get('joints',[])) for s in skins]})
                report += ['Format: GLB','Generator: '+str(entry.get('generator')),f'Meshes: {len(meshes)}, skins: {len(skins)}, animations: {entry["animations"]}', 'Materials: '+str(entry['materials']), 'Primitives: '+str(prims),'']
    else:
        try:
            raw=subprocess.check_output(['7z','l','-slt',str(p)],text=True,errors='replace',timeout=30)
            if '----------' not in raw:raise ValueError('No 7z file member listing')
            blocks=raw.split('----------',1)[1].split('\n\n')
            members=[]
            for b in blocks:
                d={}
                for line in b.splitlines():
                    if ' = ' in line:
                        k,v=line.split(' = ',1);d[k.strip()]=v.strip()
                if d.get('Path') and d.get('Folder')!='+':members.append(d)
            entry['format']='archive'
            entry['members_count']=len(members)
            entry['uncompressed_bytes']=sum(int(x.get('Size','0')) for x in members)
            entry['extensions']=dict(collections.Counter(pathlib.PurePosixPath(x['Path']).suffix.lower() or '(none)' for x in members))
            entry['members']=[{'path':x['Path'],'size':x.get('Size','?')} for x in members[:400]]
            report += [f'Archive entries: {len(members)}, unpacked: {entry["uncompressed_bytes"]:,} bytes','Extensions: '+str(entry['extensions']),'','### Contents','']
            for x in members[:180]:report.append(f'- {x["Path"]} ({x.get("Size","?")} B)')
            if len(members)>180:report.append(f'- ...and {len(members)-180} more entries')
            docs=[x for x in members if re.search('licen[cs]e|readme|eula|credits|copyright|attribution',x['Path'],re.I) and int(x.get('Size','99999999'))<30000]
            if docs:
                report += ['','### Potential licensing documentation','']
                for x in docs[:10]:
                    report.append('- '+x['Path'])
                    if pathlib.PurePosixPath(x['Path']).suffix.lower() in ('.txt','.md','.json'):
                        try:
                            content=subprocess.check_output(['7z','e','-so',str(p),x['Path']],timeout=15).decode('utf-8',errors='replace')
                            report.append('File contents (up to 6000 chars):')
                            report.append('~~~')
                            report.append(content[:6000].replace('~~~',''))
                            report.append('~~~')
                        except Exception as ex:report.append('Could not read: '+str(ex))
            report.append('')
        except Exception as ex:
            entry['format']='unknown';entry['listing_error']=str(ex)
            report += ['Archive listing unavailable: '+str(ex),'']
    json_results[name]=entry
(outdir/'hair-priority-inventory.md').write_text('\n'.join(report)+'\n')
(outdir/'hair-priority-inventory.json').write_text(json.dumps(json_results,indent=2)+'\n')
print('DONE:',{k: (v.get('format'),v.get('members_count'),v.get('skins'),v.get('animations')) for k,v in json_results.items()})
