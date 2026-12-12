# The Wild: consoles and game outfits

This is the private GitHub editing and reference folder. The live game still runs from its private ChatGPT Sites projects on Cloudflare. A GitHub commit here does not deploy the game or replace live account data.

## Where to edit

- [Kyresearcher master console](Lake/dist/dad-fishing/owner-console.mjs)
- [Jan and Jess character editor](Lake/dist/dad-fishing/character-editor.mjs): shared code; each account can edit only its own character.
- [Lake controls](Lake/dist/dad-fishing/overnight.html)
- [Upload outfit and stored clothing](Lake/dist/dad-fishing/wardrobe-upload.mjs)
- [Cabin wardrobe shortcuts](Cabin/dist/cabin/index.html)
- [Account routing and roles](Lake/worker/index.js)
- [Outfit GLBs and edit notes](outfits/README.md)

Paths under `Lake/` and `Cabin/` mirror each private Sites project. Apply changes to those matching files, test, and publish the appropriate private project; then keep the GitHub copies in sync. This folder contains the console source, not all game dependencies. Snapshot: Lake `e770fdb`, Cabin `9b5ff95`.

No passwords, account databases, saved player uploads, or character body models are stored in this folder.
