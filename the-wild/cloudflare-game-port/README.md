# The Wild: private Cloudflare staging game

This is the isolated playable test package for Lake, Cabin and Dad’s camp, not the live game. The dedicated Worker watches this folder on main. No WVLRP production routes, original accounts, or saved player uploads were migrated. Staging uses the clothed Yan travel avatar in the cabin and the separate original cabin build is untouched.

Cloudflare Access protects the entire hostname, and the Worker also checks the signed Access assertion, its issuer and audience, and the configured owner account for every request, including static assets. Keep this owner-only for staging.

This Worker binds only `the-wild-game-staging-db`. The staging wardrobe stores small file chunks in that database because the account’s R2 is not enabled. No billing change was made. Apply staged schemas in `drizzle/` only to that database. Do not use this staging deployment for live account migration.
