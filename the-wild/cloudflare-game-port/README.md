# The Wild: Cloudflare game transfer preparation

This is the unpublished game-port preparation, separate from the working cloudflare-staging demo. The source manifest lists selected runtime files from the Lake, Cabin and Dad's camp snapshots. The assembled assets stay private until they are reviewed and a separate staging Worker is protected. This directory alone does not deploy the game.

The game port uses one origin for all three locations. The staging adapter requires a verified Cloudflare Access JWT for the expected issuer, audience and owner before it serves any route, including direct static assets. Configure WILD_ACCESS_ISSUER, WILD_ACCESS_AUD and WILD_STAGE_OWNER in Cloudflare; don't place login credentials or player data in Git. The Wrangler template has no live domain and does not enable workers.dev or previews. Set up an empty staging D1 database, apply the game's schema migrations, and use a separate private staging R2 bucket before enabling the staging hostname.

The live Sites game, DNS, assets, logins and wardrobe storage have not been changed. Review asset references, test staging with fresh accounts, and verify access isolation before moving anything live.
