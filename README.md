# Team

Team is a web app for a work team: meetings, actions, clocking in and **Documentation** – the document requirements for a
project, the document plan, the files delivered (named by the rules, checked, approved) and the report. Everything people
write and every file is **encrypted on their own device** with the team's key; the server only ever sees ciphertext, ids,
times, names, e-mails and roles.

It runs on Cloudflare: one Worker (`worker.js`) with one Durable Object (`TeamStore`, the team's records) and one R2 bucket
(`team-files`, the encrypted file pieces). Who someone is comes from Cloudflare Access (an e-mail code); what they may see
and do is decided by the team's own member list and roles.

## What is where

| | |
|---|---|
| `public/` | the app: `index.html`, `app.js`, `app.css`, the service worker `sw.js`, `up-worker.js` (sends file pieces off the page) |
| `public/dc/` | Documentation: `doc-control.js` (the steps), `doc-naming.js` (file naming, suggestions, the file viewer), `xlsx-view.js`, `paged-pdf.js` (PDFs made on the device), `filedrop.js`, `ns.js` (NS 3451 codes), `words.js` (Norwegian words), `dc.css`, the icon font `bi/` |
| `public/dc/vendor/` | third-party code, loaded only when needed – see *Licences* |
| `public/upload/` | the page a contractor opens from an upload link (no account – the link is the permission) |
| `worker.js` | the server: sign-in check, the team's records, access per project, files, upload links, push |
| `wrangler.jsonc` | Cloudflare's settings for the Worker |
| `build.py` | stamps a release (run it after every change in `public/`) |
| `tests/` | automatic tests with made-up data – they run the real `worker.js` in a stand-in for Cloudflare |

## Working on it

```
python3 build.py              # after every change in public/
cd tests && npm install
node run.js -j 2              # all tests (or: node run.js dwg files – only some)
```

GitHub runs `build.py --check` and all tests on every push and every night. Fix a red run before anything else.

Things to keep:

- **Nothing personal in the repo** – tests use made-up data only. Secrets live in the Cloudflare dashboard, never here.
- **Encryption stays on the device.** The Worker must never receive readable text or file contents.
- **Words:** Norwegian and English for every text. In `app.js`: `L('English', 'Norsk')`. In `public/dc/`: `k('ui.some-name', 'English')`
  with the Norwegian added to `public/dc/words.js`.
- **Heights:** write `calc(var(--tvh, 1vh) * N)` instead of `Nvh` – Team scales itself to the screen and plain `vh` doesn't follow.
- **Icons:** `public/dc/bi/` is a trimmed Bootstrap Icons font – a new `bi-…` icon has to be in it.
- **The DWG viewer** (`public/dc/vendor/dwg/`) is a bundle of the mlightcad viewer – see `LICENSES.md` there for what it is made from.

## Putting it on your own Cloudflare

1. **Worker:** Cloudflare → Workers & Pages → Create → connect this repository (root directory `/`, no build command).
   The deploy creates the Durable Object and the R2 bucket `team-files`.
2. **Address:** add your own domain to `routes` in `wrangler.jsonc` (for example `team.yourcompany.no`).
3. **Cloudflare Access:** Zero Trust → Access → Applications → a self-hosted app for that address, login with one-time
   e-mail code, a policy that lets in the e-mails (or the domain) that may use Team. Also add a **Bypass** policy for the
   paths `/upload/*` so contractors can use their upload links without signing in (what they send is encrypted with the
   link's key, and the Worker checks the link).
4. **Variables** on the Worker (Settings → Variables, plain text):
   - `TEAM_DOMAIN` – your Access team domain, e.g. `https://yourcompany.cloudflareaccess.com`
   - `POLICY_AUD` – the Access application's AUD tag
   - `OWNER` – the e-mail of the person who owns Team (makes teams, sees everything)
   - `ORIGIN` – Team's address, e.g. `https://team.yourcompany.no`
5. **Optional secrets** (Settings → Variables → Secret), only for the owner's "ask for the e-mail code again after …"
   setting: `CF_API_TOKEN` (Access: apps and policies + organizations, edit) and `CF_ACCOUNT_ID`.
6. Open the address, sign in with the owner's e-mail and make the team and its passcode.

## Owner and licence

**Team is owned by JP Lundberg (GitHub: Jpme96). © 2026 JP Lundberg – all rights reserved.** It may not be copied,
changed, used or passed on without JP's written permission. See `LICENSE`.

This repository is a copy of Team as of 30 November 2026. Team is developed further in JP's own copy, which runs live;
this one is not kept in step with it automatically.

Third-party code in `public/dc/vendor/` keeps its own licences: jsPDF (MIT), html2canvas (MIT), pdf.js (Apache-2.0),
tesseract.js (Apache-2.0, `ocr/LICENSE-tesseract.js.md`) and the DWG viewer (`dwg/LICENSES.md`: mlightcad – MIT;
LibreDWG – GPL-3.0, only in its own worker files). Team is not sold or given to others.
