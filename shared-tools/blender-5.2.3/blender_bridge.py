#!/usr/bin/env python3
"""Restore verified WVLRP Blender and execute jobs in the current Linux runtime."""
import argparse, datetime, hashlib, json, os, platform, shutil, subprocess, tarfile, tempfile, urllib.request, urllib.parse
from pathlib import Path

SHA256 = '78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec'
REPO = 'copperisbetter-lang/WVLRP-Skeleton-Key-Private'
TAG = 'blender-5.2.3-linux'
ASSET = 'blender-5.2.3-linux-x64.1.tar.xz'
LIBRARY_ID = 'libfile_c357650776848191981f424e42bf49b4'

def checksum(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(8*1024*1024), b''):
            h.update(block)
    return h.hexdigest()

def executable(root):
    return root / 'blender-5.2.3-linux-x64' / 'blender'

def download_transfer(root, descriptor):
    data=json.loads(descriptor.read_text())
    age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(data['created_utc'])).total_seconds()
    if not 0 <= age <= 900:
        raise SystemExit('Transfer expired; rerun Blender Runtime Bridge to refresh it.')
    if data['sha256'] != SHA256 or data['asset_id'] != 676388206:
        raise SystemExit('Unexpected runtime transfer identity.')
    parsed=urllib.parse.urlparse(data['download_url'])
    if parsed.scheme!='https' or parsed.hostname!='release-assets.githubusercontent.com':
        raise SystemExit('Unexpected runtime download host.')
    root.mkdir(parents=True,exist_ok=True)
    path=root/ASSET
    temporary=path.with_suffix('.partial')
    try:
        with urllib.request.urlopen(data['download_url'],timeout=120) as response, open(temporary,'wb') as out:
            shutil.copyfileobj(response,out,8*1024*1024)
        if temporary.stat().st_size != data['size_bytes'] or checksum(temporary)!=SHA256:
            raise RuntimeError('Downloaded archive did not match release checksum')
        temporary.replace(path)
    except Exception as e:
        temporary.unlink(missing_ok=True)
        raise SystemExit('Runtime transfer failed ('+type(e).__name__+'); refresh the private descriptor and retry.') from None
    return path

def install(root, archive, transfer):
    if platform.system() != 'Linux' or platform.machine() not in ('x86_64', 'AMD64'):
        raise SystemExit('This package requires Linux x86-64.')
    root.mkdir(parents=True, exist_ok=True)
    if transfer is not None:
        archive=download_transfer(root,transfer)
    if archive is None:
        archive = root / ASSET
        if not archive.exists():
            if not shutil.which('gh'):
                raise SystemExit('Supply --archive from the authenticated GitHub workflow artifact or materialize saved Library file '+LIBRARY_ID+'. No phone re-upload is needed.')
            subprocess.run(['gh', 'release', 'download', TAG, '--repo', REPO, '--pattern', ASSET, '--dir', str(root)], check=True)
    archive = archive.resolve()
    if checksum(archive) != SHA256:
        raise SystemExit('Archive SHA-256 mismatch; refusing extraction.')
    # Filter blocks path traversal and extraction outside the destination.
    with tarfile.open(archive, 'r:xz') as tf:
        tf.extractall(root, filter='data')
    subprocess.run([str(executable(root)), '--version'], check=True)
    (root/'installation.json').write_text(json.dumps({'sha256':SHA256,'release':TAG,'repository':REPO,'archive':str(archive)},indent=2))
    print('INSTALL VERIFIED:', executable(root))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent/'blender-runtime')
    sub=p.add_subparsers(dest='command',required=True)
    ins=sub.add_parser('install'); ins.add_argument('--archive',type=Path); ins.add_argument('--transfer',type=Path)
    sub.add_parser('doctor')
    run=sub.add_parser('run');run.add_argument('args',nargs=argparse.REMAINDER)
    a=p.parse_args();root=a.root.resolve()
    if a.command=='install': install(root,a.archive,a.transfer);return
    exe=executable(root)
    if not exe.is_file(): raise SystemExit('Install Blender first with the install command.')
    if a.command=='doctor':
        subprocess.run([str(exe),'--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python-expr',"import bpy; assert bpy.app.version[:3]==(5,2,3); print('BRIDGE READY',bpy.app.version_string)"],check=True)
    else:
        args=a.args[1:] if a.args[:1]==['--'] else a.args
        raise SystemExit(subprocess.run([str(exe),'--background','--factory-startup','--disable-autoexec','--python-exit-code','1',*args]).returncode)

if __name__=='__main__': main()
