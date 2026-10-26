# G1 Brooke realistic hair and master clone — checkpoint, 2026-10-26

Owner expressly directed: build new realistic sandy-blonde Brooke hair, and **make an independent clone of that same hairstyle too**.

## Verified prerequisites
- Saved Blender 5.2.3 Linux GitHub release has launched successfully.
- FollicleFX 1.5.1 Community loaded in that Blender build in run 40396762479.
- Latest G2 nonproduction V5 working GLB pinned to commit babe9515e5c559c10b02028108d405a09de89332, source branch `g2/brooke-v5-replace-scan-hair-20261026`, current donor hair still considered too synthetic.

## Isolated work prepared
- This branch only: `g1/folliclefx-runtime-smoke-20261026`
- Groom prototype script: `tools/build_brooke_folliclefx_master.py`.
- Workflow: `.github/workflows/g1-folliclefx-runtime-smoke.yml`.
- Generator flow: load *copy* of V5 GLB, remove donor `long01` only in imported trial, generate FollicleFX scalp guides, convert guide-root placement into lightweight individual game-exportable mesh ribbons with wavy variation, create an **independent master clone** with separate vertex/material datablocks.
- Intended prototypes in `outputs/brooke-hair-g1/`: fitted GLB; standalone reusable clone GLB; composite V5 review GLB; editable BLEND with both; QA JSON.
- No approval or production claims until actual exports and rendered/mobile inspection.

## Workflows
- Earlier first attempt: run 40398975007 imported V5 but failed a Blender stale deleted RNA object reference. Fixed in script commit 02ed89570d5ab27d660686ed449836739df5d4f9.
- Next test run: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/40399221429. Status pending at time of this checkpoint; verify directly in GitHub before claiming generated files.
- Public Brooke models and Gater 2's V5 source branch are **not altered**.
- Do not deploy to wvlrp.com without #29 G1 review and phone acceptance.
