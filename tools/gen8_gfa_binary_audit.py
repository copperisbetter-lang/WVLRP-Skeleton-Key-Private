#!/usr/bin/env python3
"""Inspect owner-provided DAZ aniMate GFA true bytes and preserve originals privately.
Never represent an undecoded GFA as working BVH/GLB walking animation.
"""
import zipfile,hashlib,json,re,collections,datetime,struct,sys,pathlib,zlib,gzip,bz2,lzma
src='/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip'
z=zipfile.ZipFile(src)
root=pathlib.Path('Character-Vault/Genesis8-NewGirl/DAZ_GFA_ORIGINALS')
root.mkdir(parents=True,exist_ok=True)
all_gfa=sorted(n for n in z.namelist() if n.lower().endswith('.gfa'))
assert len(all_gfa)==39, f'Unexpected owner original GFA count: {len(all_gfa)}'
out=[]
for name in all_gfa:
    data=z.read(name)
    basename=pathlib.PurePosixPath(name).name
    target=root/basename
    if target.exists():raise RuntimeError('Duplicate basename: '+basename)
    target.write_bytes(data)
    printable=re.findall(rb'[\x20-\x7e]{6,}',data)
    strings=[b.decode('latin-1','replace')[:140] for b in printable[:35]]
    strings_at_end=[b.decode('latin-1','replace')[:140] for b in printable[-12:]]
    sample_head=data[:80]
    sample_tail=data[-64:]
    comp={}
    for codec,fn in [('zlib',zlib.decompress),('gzip',gzip.decompress),('bz2',bz2.decompress),('lzma',lzma.decompress)]:
        try:
            d=fn(data)
            comp[codec]={'unpacked':len(d),'head_hex':d[:36].hex(),'head_ascii':repr(d[:60])}
        except Exception:pass
    ds=name[:-4]+'.ds'
    script=z.read(ds) if ds in z.namelist() else b''
    ascii_script=script.decode('latin-1','replace')[:1400]
    out.append({
      'path':name,'filename':basename,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
      'header_hex':sample_head.hex(),'header_repr':repr(sample_head),
      'tail_hex':sample_tail.hex(),'first_32_as_le_u32':list(struct.unpack('<8I',sample_head[:32])) if len(sample_head)>=32 else [],
      'printable_strings_begin':strings,'printable_strings_end':strings_at_end,
      'compression_detections':comp,'paired_ds_script':ascii_script
    })
report={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'original_source_sha256':'894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408',
    'file_count':len(out),'size_sum':sum(p['bytes'] for p in out),'files':out,
    'note':'Original proprietary aniMate GFA source bytes saved; NOT decoded/converted to actual moving GLB frames. Export likely needs DAZ Studio bake.'
}
(root/'GFA_BINARY_AUDIT.json').write_text(json.dumps(report,indent=2))
print('COUNT',len(out),'BYTES',report['size_sum'])
for x in out:
    print('GFA',x['filename'],'bytes',x['bytes'],'HEAD',x['header_hex'][:56],'SCRIPT',x['paired_ds_script'][:130].replace('\n',' '))
