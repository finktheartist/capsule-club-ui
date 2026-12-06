# ★ Capsule Club UI

**Playful 3D cel-shaded gacha UI components for the web** — built with Three.js WebGL2 MRT ink outlines, 50 live holographic die-cut vinyl stickers, 78 studio foley audio clips, and **zero-build Web Components** (`<capsule-*>`) that drop into any HTML page or framework.

[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-ffe27a?style=for-the-badge&logoColor=3d2470&labelColor=3d2470)](https://finktheartist.github.io/capsule-club-ui/)
[![Web Components Playground](https://img.shields.io/badge/Playground-Web_Components-a8f0cf?style=for-the-badge&labelColor=3d2470)](https://finktheartist.github.io/capsule-club-ui/demo-elements.html)
[![Zero Build](https://img.shields.io/badge/Build_Step-None_(ES_Modules)-99d6ff?style=for-the-badge&labelColor=3d2470)](#-quick-start)
[![License: MIT](https://img.shields.io/badge/License-MIT-ff9bc8?style=for-the-badge&labelColor=3d2470)](./LICENSE)

<p align="center">
  <a href="https://finktheartist.github.io/capsule-club-ui/">
    <img src="./docs/grid-preview.png" alt="Capsule Club UI — All 6 Interactive 3D Gacha Components" width="100%">
  </a>
</p>

## Live Demos

- **[All 6 Interactive Bento Grid](https://finktheartist.github.io/capsule-club-ui/)** — Play with all 6 live 3D widgets side by side at 60fps
- **[Single Stage Viewer](https://finktheartist.github.io/capsule-club-ui/stage.html)** — Full-viewport inspection of each component
- **[Web Components Playground](https://finktheartist.github.io/capsule-club-ui/demo-elements.html)** — Copy-paste `<capsule-*>` HTML tags with a live native DOM event log

---

## Quick Start

Drop one `<script type="module">` tag onto any page — works in plain HTML, React, Vue, Svelte, Astro, or anything that renders HTML:

```html
<script type="module" src="https://finktheartist.github.io/capsule-club-ui/capsule-club.js"></script>

<capsule-toggle id="myToggle" height="420"></capsule-toggle>

<script>
  const toggle = document.getElementById('myToggle');
  toggle.addEventListener('change', (e) => {
    console.log('Toggled!', e.detail); // { checked: true, sticker: { id, name, tier } }
  });
</script>
```

You can also listen to all widgets on a page with a single bubbling event:

```js
document.addEventListener('capsule-event', (e) => {
  console.log(e.detail.component, e.detail.event, e.detail);
});
```

---

## All 6 Components

| # | Custom Element | UI Role | Native DOM Event | Event `detail` | Method |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 01 | `<capsule-star-pull>` | 1★–5★ Rating Gacha Machine | `pull` | `{ stars, id, name, tier, line, isNew, collected, total }` | `.pull(stars = 5)` |
| 02 | `<capsule-toggle>` | Tactile 3D Capsule Toggle Switch | `change` | `{ checked, sticker: { id, name, tier } \| null }` | `.toggle()` |
| 03 | `<capsule-dropzone>` | Glass-Chamber File Dropzone | `drop` | `{ name, size, tier, kind, subtitle }` | `.reset()` |
| 04 | `<capsule-claw>` | 2-Axis Gantry Claw Dropdown Picker | `select` | `{ slot, id, name, tier }` | `.shuffle()` |
| 05 | `<capsule-loader>` | 5-Capsule Rail Progress Loader | `complete` | `{ items: [{ tier, id, name }, ...] }` | `.reload()` |
| 06 | `<capsule-plunger>` | Spring-Loaded Pull-to-Launch Action | `launch` | `{ power, tier, id, name }` | `.launch(power = 0.95)` |

### Element Attributes & Styling

Every `<capsule-*>` element supports:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `width` | CSS length / px | Frame width (defaults to `100%`) |
| `height` | CSS length / px | Frame height (defaults to `420px`–`460px` per component) |
| `grid` | boolean | Enables smart GPU pacing: **60fps** on hover/interaction, **15fps** ambient idle, **0% GPU** when scrolled off-screen or hidden |
| `borderless` | boolean | Removes the default Capsule Club plum border, radius, and offset shadow |
| `lazy` | boolean | Adds `loading="lazy"` to the inner scene frame |
| `base` | URL | Overrides the base directory used to load `./components/<slug>/index.html` |

Customize the outer frame with CSS custom properties:

```css
capsule-claw {
  --capsule-border: 3px solid #3d2470;
  --capsule-radius: 24px;
  --capsule-shadow: 0 6px 0 #3d2470;
}
```

---

## 50 Holographic Die-Cut Vinyl Stickers

Every prize across all 6 components is rendered as a thick **3-layer 3D holographic vinyl sticker** (`frontMesh` + `coreMesh` + `backMesh`) with:

- View-angle rainbow prism diffraction (`prismSpectrum`) that reacts to spin, drag, and tilt
- Tier-escalated foil intensity & twinkling micro-star glitter from **1★ Common** up to **5★ Secret Holo**
- Opaque `#3d2470` ink-line preservation so linework stays punchy over the foil
- Procedural lavender-cream **Capsule Club ★ peel-back sticker backing** with diagonal kiss-cut split line on 180° flip

<p align="center">
  <img src="./docs/holo-stickers.png" alt="Live 3D Holographic Sticker Shader — Front Foil & 180° Peel-Back Card Backing" width="100%">
</p>

<details>
<summary><strong>Browse all 50 included stickers (10 per rarity tier, 1★–5★ · MIT licensed)</strong></summary>
<br>
<img src="./docs/all-50-stickers.png" alt="Complete 50 Capsule Club Die-Cut Vinyl Stickers" width="100%">
</details>

### Make Your Own Die-Cut Stickers

Drop any transparent or solid-background PNG into the included Python script (`pip install pillow numpy`) to generate a matching `512×512` WebP sticker with warm-cream kiss-cut vinyl border and `#3d2470` plum ink rim:

```bash
python3 tools/make-sticker.py artwork.png stickers/my-character.webp
```

Options: `--size 512`, `--border 22`, `--ink 6`, `--chroma auto|always|none`, `--tol 46`.

---

## Under the Hood

- **2-Weight WebGL2 MRT `InkPipeline`** (`engine/cc-engine.js`) — Renders diffuse color + quantized world normals + per-part object IDs into a single Multiple Render Target pass, then resolves crisp outer silhouettes + selective inner seam ink in one analytic fragment pass with segment-bridged `3×3` Euclidean anti-aliasing (`sharpInner`).
- **Hardware Scissor Bounding-Box Culling** — Projects each scene's active 3D bounding box to screen space and clamps MRT clears & resolve draws to the dirty union rectangle, cutting GPU fillrate by **5×–7×** so all 6 live 3D widgets run at a locked 60fps on desktop and mobile.
- **78 Studio Foley WAVs** — Mechanical capsule latches, gantry glides, spring stretches, glass clinks, confetti pops, and escalating 1★–5★ chimes (`components/*/sound.js` + `sounds/*.wav`).
- **Zero Build / Zero Bundler** — Plain ES modules + Three.js `0.170.0` via import map. Clone, serve, and hack immediately.

---

## Run Locally / Self-Host

```bash
git clone https://github.com/finktheartist/capsule-club-ui.git
cd capsule-club-ui
python3 -m http.server 8080
```

Open `http://localhost:8080/` in your browser (or deploy the folder directly to GitHub Pages, Netlify, Cloudflare Pages, or Vercel — no build command needed).

### Repository Layout

```text
capsule-club-ui/
├── capsule-club.js             # Zero-build Web Components (<capsule-*>)
├── engine/cc-engine.js         # Shared WebGL2 MRT InkPipeline, holo stickers, VFX
├── components/
│   ├── star-pull/              # 01 · Rating Gacha
│   ├── toggle/                 # 02 · Capsule Toggle
│   ├── dropzone/               # 03 · File Dropzone
│   ├── claw/                   # 04 · Claw Select
│   ├── loader/                 # 05 · Rail Loader
│   └── plunger/                # 06 · Spring Plunger
├── stickers/                   # 50 die-cut WebP stickers + catalog.json
├── tools/make-sticker.py       # Custom PNG → die-cut WebP sticker CLI
├── index.html                  # All 6 Interactive Bento Grid
├── stage.html                  # Single Stage Viewer
├── demo-elements.html          # Web Components Playground + Live Event Log
└── docs/                       # Showcase previews
```

---

## License

**MIT License** — free to use, remix, ship commercially, and build upon. Applies to everything in this repository: source code, GLSL shaders, all 50 character stickers, and all 78 studio foley audio files. See [LICENSE](./LICENSE).
