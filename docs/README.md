# Builder Studio Skills — mobile web app

A self-contained, mobile-first web app for browsing the Builder Studio skillset
catalog. Built to open in Safari on iPhone and be added to the Home Screen as a
standalone Progressive Web App.

## Files

- `index.html` — the entire app (HTML/CSS/JS, no build step, no dependencies)
- `catalog.json` — a copy of the catalog read by the app
- `manifest.webmanifest` + `icon.svg` — Home Screen / PWA install support

## Open it on your phone

### Option A — GitHub Pages (gives you a real https URL)

1. In this repo: **Settings → Pages**.
2. Source: **Deploy from a branch**, branch `main` (or this branch), folder **`/docs`**.
3. Wait ~1 minute, then open the published URL in Safari.
4. Tap **Share → Add to Home Screen** to install it as an app icon.

### Option B — a local shell on your phone (e.g. a-Shell, iSH, Termux)

From inside the `docs/` folder:

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000` in Safari on the same device.
(Opening `index.html` as a `file://` won't work — browsers block `fetch` of
local files, so it must be served over http.)

## Keeping the catalog current

The app reads `docs/catalog.json`. Refresh it from the master catalog with:

```bash
cp master-skill-repository.json docs/catalog.json
```
