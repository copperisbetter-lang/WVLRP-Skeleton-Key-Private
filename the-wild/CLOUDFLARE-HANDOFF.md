# The Wild: edit, publish, and test on Cloudflare

**Status (December 12, 2026, ET):** The GitHub pipeline deployed the full private staging copy with Stacey Lake, your cabin, and Dad’s camp. Cloudflare Access let the owner reach the game sign-in screen after the fix in `4b0903ad`. The staging account database and wardrobe storage responded. The test master account was eligible but not active when checked. Playing through all three scenes and a live outfit upload still need a test. The original live game, logins, saved outfits, and WVLRP links have not changed.

## 1. Open the right files

Start in the private repository, on `main`. The folder [cloudflare-game-port](cloudflare-game-port/) is what Cloudflare deploys. Use these files for staging edits:

| What you want to edit | File |
|---|---|
| Owner console | [owner-console.mjs](cloudflare-game-port/assets/dad-fishing/owner-console.mjs) |
| Jan and Jess character controls | [character-editor.mjs](cloudflare-game-port/assets/dad-fishing/character-editor.mjs). They share the file but can edit only their own characters. |
| Upload Outfit and Stored Clothing panels | [wardrobe-upload.mjs](cloudflare-game-port/assets/dad-fishing/wardrobe-upload.mjs) |
| Cabin buttons below the camera controls | [cabin/index.html](cloudflare-game-port/assets/cabin/index.html) |
| Editable game outfit source files | [outfits](outfits/). This is a source folder, not a live wardrobe. |

The `Lake/` and `Cabin/` folders outside `cloudflare-game-port/` are source copies for the original game. Changing those copies or `outfits/` alone does not publish anything. To ship a bundled outfit to staging, put its runtime-ready file in the watched game folder and update the outfit reference there in the same change. For a personal test outfit, use the in-game uploader with a compatible clothing-only GLB (static, self-contained, no animation, up to 8 MiB). A rigged source outfit may need a separate export first.

## 2. Make a change and publish it to staging

1. Edit the intended game file on a branch. Keep each change small enough to test and undo.
2. For sign-in or routing changes, run `node --test worker/access.test.mjs` from `the-wild/cloudflare-game-port/` before merging. Review the changed files so you don’t accidentally include a credential, user upload, or unrelated asset.
3. Open a pull request into `main` and merge once the change is ready for the private test game. Cloudflare’s GitHub integration picks up changes under `the-wild/cloudflare-game-port/` on `main`. No manual upload is needed for that path.
4. Sign in to the [Cloudflare dashboard](https://dash.cloudflare.com/). Open **Workers & Pages → the-wild-game-staging**. Check the build log and **Deployments** for the matching GitHub commit. Wait for a successful deployment before opening the game. The similarly named `the-wild-staging` worker is just a pipeline check; it does not host the game.
5. If a build fails, save the commit and first error from the log. If a deployed change breaks staging, revert that commit in GitHub and verify that the revert deploys. Don’t change the original game to troubleshoot a staging issue.

[Cloudflare Workers Builds documentation](https://developers.cloudflare.com/workers/ci-cd/builds/)

## 3. Sign in and test

1. Open [The Wild staging game](https://the-wild-game-staging.copperisbetter.workers.dev/) and sign in through Cloudflare Access with the authorized owner account.
2. At The Wild’s own sign-in, use a staging game account. To activate the staging owner for the first time, open [staging master setup](https://the-wild-game-staging.copperisbetter.workers.dev/master-setup) after passing Cloudflare Access. Choose a fresh password directly on the site, not the one from the live game. Staging has a separate database.
3. Test that the owner starts in the cabin as Yan and can open the owner console. Check the Lake and Dad’s camp links, then return to the cabin. Staging uses the travel outfit for Yan; it doesn’t replace the original cabin avatar.
4. Test **Upload Outfit → Stored Clothing → Swap outfit**. Confirm the new outfit replaces the old one instead of stacking, and that the current outfit stays on if a swap fails. Refresh and check what was saved.
5. Before any wider rollout, test Jan and Jess separately: each should start in the cabin as her own character, have her own editor, and have no owner-console access. The current Cloudflare gate is owner-only. Don’t loosen it to let testers in; role checks can be done with separate staging game logins from the authorized Cloudflare session if those logins are set up.

## 4. Keep staging separate from live

- The staging wardrobe uses a temporary storage adapter in its own Cloudflare D1 database. R2 was not enabled and no billing changes were made. Don’t point staging at the live database or import live passwords.
- The staging Access fix has a temporary signing-key fallback that expires **December 19 at 7 p.m. ET** (December 20 at 00:00 UTC). Verify live key retrieval or replace the fallback with a durable fix before then. Keep the signature and owner checks in place.
- Before a live move: finish staging tests, back up the original game and account/wardrobe data, plan and verify how identities and saved data will carry over, and agree on the public link and rollback plan. Only then switch the live link. A GitHub push today updates **private staging only**.
