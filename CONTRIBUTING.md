# Contributing to Capsule Club UI

Thanks for wanting to build with **Capsule Club UI**! Every component in this kit is zero-build static HTML + ES modules + Three.js WebGL2, so getting started takes seconds.

## Local Development

Clone the repository and serve it with any static HTTP server:

```bash
git clone https://github.com/finktheartist/capsule-club-ui.git
cd capsule-club-ui
python3 -m http.server 8080
```

Then open:
- `http://localhost:8080/` — All 6 Bento Grid
- `http://localhost:8080/stage.html` — Single Stage Viewer
- `http://localhost:8080/demo-elements.html` — Web Components Playground

## Architecture

- **`engine/cc-engine.js`** — Shared WebGL2 MRT `InkPipeline` (2-weight cel outlines with bounding-box scissor culling), `toonMat`, `makeSplitCapsule`, `loadHoloSticker` (3-layer 3D holographic vinyl sticker shader with peel-back card backing), `FxStage` (sakuga bursts/smoke/confetti), `watchCanvasActive`, and `emitComponentEvent`.
- **`capsule-club.js`** — Zero-dependency Custom Elements (`<capsule-star-pull>`, `<capsule-toggle>`, `<capsule-dropzone>`, `<capsule-claw>`, `<capsule-loader>`, `<capsule-plunger>`) wrapping the standalone component scenes with native DOM `CustomEvent`s and methods.
- **`components/<name>/`** — Self-contained component `index.html`, `sound.js`, and studio foley `.wav` files.
- **`stickers/`** — 50 pre-cut `512×512` WebP holographic die-cut stickers + `catalog.json`.

## Adding Custom Stickers

Use the included Python tool (requires `pillow` and `numpy`):

```bash
python3 tools/make-sticker.py input.png stickers/my-character.webp
```

Works with both transparent PNGs and solid-background PNGs (`--chroma auto`). Add your sticker metadata to `stickers/catalog.json` (and `STICKER_CATALOG` in `engine/cc-engine.js`) to include it in the randomized capsule pool.

## Pull Request Checklist

- Zero build step required — keep all code plain modern ES modules.
- No hardcoded hostnames or absolute URLs in component code.
- Test on desktop and mobile viewports with zero console errors, WebGL errors, or 404s.
- Keep `watchCanvasActive` / `?grid=1` GPU pacing intact so multi-widget pages stay locked at 60fps.
- All contributions are licensed under the repository's [MIT License](./LICENSE).
