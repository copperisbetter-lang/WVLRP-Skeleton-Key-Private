# G1 isolated Blender + FollicleFX smoke test — 2026-10-26

Private branch: `g1/folliclefx-runtime-smoke-20261026`

## Confirmed
- GitHub Release tag: `blender-5.2.3-linux`
- Release file: `blender-5.2.3-linux-x64.1.tar.xz`, 385,331,224 bytes.
- Release SHA-256: `78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec`.
- Downloaded and checksum verified in GitHub Actions.
- Executable launch verified: log `WVLRP_BLENDER_OK 5.2.3 LTS`.
- FollicleFX Community Linux archive acquired from the official website using Playwright, 48,358,075 bytes and 378 ZIP entries; those counts match the user's uploaded ZIP inspected separately.
- Extracted under `~/.config/blender/5.2/scripts/addons/folliclefx`.
- Blender successfully enabled the addon using `addon_utils.enable('folliclefx')`.
- Logs: `FollicleFX: Core library loaded successfully (v1.5.1)`, `FollicleFX: Addon registered successfully`, `WVLRP_FOLLICLEFX_ENABLED (1, 5, 1)`.
- Run: https://github.com/copperisbetter-lang/WVLRP-Skeleton-Key-Private/actions/runs/40396762479

## Unrelated final step failure
- `actions/upload-artifact@v4` failed due to repository's artifact storage quota. The add-on enable command completed successfully before this step.
- Do not interpret the overall red check as a Blender/FollicleFX failure.

## Safety / next gate
- This branch is an isolated runtime test. No approved Brooke or Sophie models were edited.
- No Brooke hairstyle has been generated, rigged or exported by this test. The next separate task is to groom on a verified working clone and export a preview.
- No game deployment occurred.
