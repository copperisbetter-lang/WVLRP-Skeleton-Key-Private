from pathlib import Path
from fnmatch import fnmatch
import json, re, subprocess
root=Path.cwd()
out=Path('/tmp/wild-game-port/package')
sources={
 'lake': ('wild-master-roles', '', ['dist/index.html','dist/welcome.html','dist/wild-entry.*','dist/master-setup.*','dist/dad-fishing/*','worker/*','drizzle/*']),
 'cabin': ('cabin-forest-audio','', ['dist/cabin/*','dist/motion-editor/r87-motions.json']),
 'camp': ('dad-camp-audio-new', 'camp/', ['dist/*']),
}
asset_replaces={
 'https://yan-portrait-viewer.copperisbetter.chatgpt.site/cabin/':'/cabin/',
 'https://wvlrp-daylight-beach-cast.copperisbetter.chatgpt.site/':'/',
 'https://dads-campsite.copperisbetter.chatgpt.site/':'/camp/',
}
files=[]
for world,(sub,prefix,patterns) in sources.items():
 repo=root/sub/'.sites-checkout'
 paths=subprocess.check_output(['git','-C',repo,'ls-files','-z']).decode().split('\0')
 sha=subprocess.check_output(['git','-C',repo,'rev-parse','HEAD']).decode().strip()
 for name in paths:
  if not any(fnmatch(name,p) for p in patterns): continue
  if world=='lake' and name.startswith('dist/dad-fishing/'):
   rel=name.removeprefix('dist/dad-fishing/')
   if rel in {'index.html','fishing-preview.html'}:continue
   if re.match(r'cecil-lakeshore.*\.glb$',rel) and rel!='cecil-lakeshore-relaxed.glb':continue
   if rel.startswith(('cast/actors/','cast/sand-swimwear-assets/')):continue
   if rel.startswith('cast/polished/') and rel.endswith('.glb'):
    if any(s in rel for s in ['woman-3-greeting','kid-girl-7.glb','kid-boy-6.glb','kid-boy-9.glb']):continue
  if world=='cabin' and 'checkpoint-sunlit' in name:continue
  data=(repo/name).read_bytes()
  if name.startswith('dist/'):
   dest='assets/'+prefix+name.removeprefix('dist/')
  else:dest=name
  if name.endswith(('.html','.js','.mjs','.css')):
   s=data.decode()
   for a,b in asset_replaces.items():s=s.replace(a,b)
   if name=='worker/index.js':
    s=s.replace("subject&&email?.trim().toLowerCase()==='copperisbetter@gmail.com'","subject&&email==='staging-verified-owner'")
   data=s.encode()
  p=out/dest
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(data)
  files.append((world,sha,name,dest,len(data)))
(out/'manifest.json').write_text(json.dumps(files,indent=2))
print(f'{len(files)} files; {sum(r[4] for r in files):,} bytes; largest {max(r[4] for r in files):,} bytes')
