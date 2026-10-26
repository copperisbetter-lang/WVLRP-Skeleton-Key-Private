# Blender 5.2.3 Linux x64: WORKING runtime bridge

Verified October 25, 2026 by G2. This supersedes the earlier staging-only status.

## Permanent source
Private repository: copperisbetter-lang/WVLRP-Skeleton-Key-Private
Release: blender-5.2.3-linux
Asset: blender-5.2.3-linux-x64.1.tar.xz (asset ID 676388206)
Size: 385331224 bytes
SHA-256: 78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec

## What actually passed
Workflow run 40248607144 retrieved the private release, verified its checksum, launched Blender 5.2.3 LTS, and prepared an authenticated direct transfer. G2 then downloaded that complete release into a separate fresh local directory, checked the same checksum, installed and launched it. That GitHub-restored executable opened Rob's original .blend, saved a separate working copy, reopened it, and verified 69 objects, 59 meshes, 215 bones, 199 shape-key blocks and 1 action. See bridge-proof.json.

## How any Gator restores it without another phone upload
1. Use the connected GitHub tool to fetch shared-tools/blender-5.2.3/blender_bridge.py from this private repo. Write its returned UTF-8 content to the current Linux workspace.
2. Fetch shared-tools/blender-5.2.3/runtime-transfer.json privately. Do not print its download_url, put it in issue #29, or place the descriptor in a public repo. It is a temporary signed release download capability; no account token is included.
3. If the descriptor is more than 15 minutes old, update bridge-request.txt with the current timestamp using fetch_file + update_file and its current SHA. This triggers .github/workflows/blender-runtime-bridge.yml. Read the latest run/jobs until success, then fetch runtime-transfer.json again. Each restore uses the existing release. No artifact storage, new subscription, or phone download/upload is required.
4. Run: python3 blender_bridge.py --root /ABS/LOCAL/blender-runtime install --transfer /ABS/LOCAL/private-runtime-transfer.json
5. Run: python3 blender_bridge.py --root /ABS/LOCAL/blender-runtime doctor
6. Run a job: python3 blender_bridge.py --root /ABS/LOCAL/blender-runtime run -- -t 2 --python /ABS/LOCAL/job.py
7. Delete the local transfer descriptor after installation. A fresh chat needs its own restoration because local execution environments are temporary.

The launcher also supports install --archive /ABS/LOCAL/archive.tar.xz and authenticated gh release download when gh credentials are already available. The identical saved upload is recoverable through Library ID libfile_c357650776848191981f424e42bf49b4 if a connector outage blocks GitHub.

## Scope and limits
This runs Blender's actual headless executable and Python API in the agent's Linux environment. It does not embed the desktop Blender UI in chat or install it on Doug's Android. Model files must also be made available in that environment. Open/save/data inspection passed; this is not a test of every rig control, animation, renderer, or third-party add-on. Embedded model scripts are disabled by default; the model's rig_ui.py was skipped. Review required scripts before enabling them for a specific job. Save edits to working copies.

## Why this bridge exists
GitHub connector reads private release metadata but cannot directly return the large release binary. GitHub Actions can authenticate to the release and prepare a short-lived direct transfer descriptor in this same private repo. The local launcher consumes that descriptor, restricts the download host and asset identity, verifies all bytes, and extracts the package. Actions artifact storage is full; the successful implementation does not use artifacts.

Workflow token has contents:write solely so it can refresh the private descriptor; it is never written to the descriptor or logs. Existing production website and avatar sources are outside this bridge's scope.
