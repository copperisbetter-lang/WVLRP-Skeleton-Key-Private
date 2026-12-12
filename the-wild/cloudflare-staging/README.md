# The Wild: direct Cloudflare deployment test

This folder is a standalone pipeline test. It does not serve the game or copy game data. There are no routes to WVLRP.com, no game files, no account secrets, and no storage bindings. Cloudflare's own Git integration is the deployment service; no AI account or manually shared API token is required.

## One-time connection

In [Cloudflare Workers & Pages](https://dash.cloudflare.com/?to=/:account/workers-and-pages), choose **Create application → GitHub**. Authorize the Cloudflare GitHub app for **only** the private `copperisbetter-lang/WVLRP-Skeleton-Key-Private` repository, then import that repo. Use these settings:

| Setting | Value |
| --- | --- |
| Worker name | `the-wild-staging` |
| Production branch of this staging Worker | `main` |
| Root directory (in Advanced settings) | `the-wild/cloudflare-staging` |
| Build command | `node build.mjs && node --test worker.test.mjs` |
| Deploy command | `npx --yes wrangler@4.92.0 deploy` |

Choose **Save and Deploy**. Under **Settings → Build**, disable other-branch previews and set the build watch include path to `the-wild/cloudflare-staging/**`. Do not connect an existing live Worker or add a custom domain. After the first build succeeds, open the Worker URL from the dashboard and add `/healthz`. It should return `ok: true` with the Git commit prefix. A later commit in this folder should automatically update that value.

## Before publishing the game itself

Copy and verify the complete game source/assets, including the Lake, cabin and camp, under a separate deployable package. The existing console snapshot isn't a runnable game. Replace the Sites-specific owner identity with verified owner access on the new deployment, then test logins and wardrobe on separate D1 and R2 staging resources. Preserve live account/saved outfit data with a verified migration plan; never put it in GitHub. Verify on a staging link before changing the live game or WVLRP domain.

[Cloudflare Workers Builds setup](https://developers.cloudflare.com/workers/ci-cd/builds/)

A README-only change can be used to verify the staging build trigger without modifying runtime behavior.
