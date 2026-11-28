#!/usr/bin/env python3
"""Read-only, hash-gated recovery from the private WVLRP inventory.
Requires an authorized gh CLI or an already available local copy/checkout.
Never publishes, overwrites, or marks an unverified file as recovered.
"""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
REPOS = ('Wvlrp', 'WVLRP-Skeleton-Key-Private')

def load(root, name):
    return json.loads((root / name).read_text(encoding='utf-8'))

def lookup(root, repo, blob, asset):
    if blob:
        c = load(root, repo + '-blob-lookup.json')
        for sha, size, ri, pi in c['objects']:
            if sha == blob:
                return {'kind':'blob','repo':c['repo'],'sha':sha,'bytes':size,
                        'ref':c['refs'][ri],'path':c['paths'][pi]}
    else:
        c = load(root, repo + '-baseline.json')
        for release in c['releases']:
            for a in release['assets']:
                if a['id'] == asset:
                    return {'kind':'release','repo':c['meta']['repo'],
                            'id':asset,'tag':release['tag'],'name':a['name'],
                            'bytes':a['size'],'digest':a.get('digest')}
    raise ValueError('Object not in this inventory snapshot')

def verify(path, obj, expected_sha256=None):
    size = path.stat().st_size
    if size != obj['bytes']:
        raise ValueError(f'Byte count mismatch: {size} vs {obj["bytes"]}')
    git = hashlib.sha1(f'blob {size}\0'.encode())
    sha = hashlib.sha256()
    with path.open('rb') as f:
        head = f.read(128); f.seek(0)
        for chunk in iter(lambda: f.read(1024*1024), b''):
            git.update(chunk); sha.update(chunk)
    digest = sha.hexdigest()
    if obj['kind'] == 'blob' and git.hexdigest() != obj['sha']:
        raise ValueError('Git blob SHA-1 mismatch')
    stored = obj.get('digest')
    if stored:
        if not stored.startswith('sha256:'):
            raise ValueError('Unsupported release digest format')
        if digest != stored[7:]:
            raise ValueError('Release SHA-256 mismatch')
    if expected_sha256 and digest != expected_sha256:
        raise ValueError('Supplied SHA-256 mismatch')
    if obj['kind'] == 'release' and not (stored or expected_sha256):
        raise ValueError('No authoritative release hash: ' + digest + '; compare against a trusted original before acceptance')
    if head.startswith(b'version https://git-lfs.github.com/spec/v1'):
        raise ValueError('Only Git LFS pointer recovered, not underlying payload')
    return {'bytes':size,'sha256':digest,'git_blob_sha1':git.hexdigest()}

def recover(obj, output, source=None, checkout=None, expected_sha256=None):
    output = output.expanduser().resolve()
    if output.exists():
        raise FileExistsError('Output already exists; refusing overwrite')
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.recovery-',dir=output.parent)
    os.close(fd); tmp = pathlib.Path(tmp)
    try:
        if source is not None:
            shutil.copyfile(source, tmp); method='local-copy'
        else:
            if checkout is not None and obj['kind']=='blob':
                cmd=['git','-C',str(checkout),'cat-file','blob',obj['sha']]
                method='local-git-object'
            elif obj['kind']=='blob':
                cmd=['gh','api','-H','Accept: application/vnd.github.raw+json',f'repos/{obj["repo"]}/git/blobs/{obj["sha"]}']
                method='authenticated-github-blob'
            else:
                cmd=['gh','api','-H','Accept: application/octet-stream',f'repos/{obj["repo"]}/releases/assets/{obj["id"]}']
                method='authenticated-github-release'
            with tmp.open('wb') as f:
                subprocess.run(cmd,stdout=f,check=True,timeout=1800)
        proof=verify(tmp,obj,expected_sha256)
        os.link(tmp, output)  # no-clobber atomic installation on same filesystem
        return {'status':'VERIFIED','method':method,'output':str(output),**proof}
    finally:
        tmp.unlink(missing_ok=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',choices=REPOS)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--blob'); g.add_argument('--asset',type=int)
    ap.add_argument('--index',type=pathlib.Path,default=ROOT)
    ap.add_argument('--output',type=pathlib.Path)
    ap.add_argument('--source',type=pathlib.Path)
    ap.add_argument('--checkout',type=pathlib.Path)
    ap.add_argument('--expected-sha256')
    args=ap.parse_args()
    if args.blob and not re.fullmatch(r'[0-9a-f]{40}',args.blob): ap.error('Invalid blob SHA')
    if args.expected_sha256 and not re.fullmatch(r'[0-9a-f]{64}',args.expected_sha256): ap.error('Invalid SHA-256')
    obj=lookup(args.index,args.repo,args.blob,args.asset)
    if not args.output:
        print(json.dumps({'status':'LOCATED_ONLY',**obj},indent=2)); return
    print(json.dumps(recover(obj,args.output,args.source,args.checkout,args.expected_sha256),indent=2))

if __name__=='__main__': main()
