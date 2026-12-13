# The Wild: private sign-in instructions

This is for **private Cloudflare staging**. The original live game still uses its existing sign-in. Its accounts, passwords, and saved outfits were not copied to staging.

## On your phone: get into the staging game

1. Open [The Wild staging game](https://the-wild-game-staging.copperisbetter.workers.dev/) in Chrome.
2. If Cloudflare Access asks you to sign in, use the authorized Cloudflare owner account. Complete any verification on Cloudflare’s page. This step only gets you through the private gate.
3. When the **The Wild** sign-in appears, use your **staging game** username and password. These are separate from your Cloudflare and GitHub logins.

## First time only: set up the staging owner

1. After passing Cloudflare Access, open [staging master setup](https://the-wild-game-staging.copperisbetter.workers.dev/master-setup) in the same browser.
2. Create a fresh staging password for `kyresearcher` in the form. Don’t reuse the live game password. Save it in your password manager if you want.
3. If setup says the account is already active, go back to [the staging game sign-in](https://the-wild-game-staging.copperisbetter.workers.dev/) and use the password you created there. You don’t need to repeat setup.
4. The owner’s expected start is the cabin as Yan. The owner console is available from the signed-in game. Jan and Jess use separate game accounts once activated; they can edit only their own characters, not open the owner console. Staging’s Cloudflare gate is owner-only, so a Jan or Jess game account by itself does not grant access to the staging site.

## If you get stuck

- **Cloudflare screen or Access denied:** check that you’re in the browser signed in as the authorized Cloudflare owner. If it still blocks you, note the stage, exact error, and any reference shown. Don’t change the access policy to get around an error.
- **The Wild sign-in appears but rejects your password:** you made it through Cloudflare. Check that you’re using the staging game password, not your live, Cloudflare, or GitHub password. If you never activated the staging owner, use master setup above.
- **GitHub says 404 for this guide:** sign into GitHub with the account that has access to this private repository, then reopen the link. GitHub sign-in only opens the files; it doesn’t log you into the game.

Keep passwords, recovery keys, and verification codes out of GitHub and chat. For publishing and rollback, see the [private Cloudflare handoff](CLOUDFLARE-HANDOFF.md).
