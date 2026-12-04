# Open6502 website

Static, dependency-free site for the Open6502 project. Published with GitHub
Pages from the `site/` directory on `main`.

## Pages

- `index.html` — **English default** landing page: an in-browser WebAssembly
  demo, the local play path, games, honest status, RTL/NEMU parity,
  architecture, area, roadmap, contribution and FAQ. It auto-detects Chinese
  OS/browser locales and redirects to `index.zh.html`; English is the fallback.
- `index.zh.html` — Chinese landing page with the same structure and assets.
- `docs.html` — **English default** technical documentation: quickstart,
  architecture, CPU/PPU/APU, bus, cartridge/mapper, verification, DiffTest,
  golden hashes, GEM6502, synthesis, 55nm roadmap, troubleshooting,
  contributing, further reading and the reusable
  `skills/xiangshan-chip-flow` playbook. It auto-detects Chinese locales and
  redirects to `docs.zh.html`.
- `docs.zh.html` — Chinese technical documentation with the same section IDs.
- `learn.html` — **English default** learning path: the three loops, the
  nine-dimension XiangShan alignment scorecard (formal verification is the ninth dimension since rubric v2; 46/100), its score history,
  a 12-week route, the transfer boundaries and a link to the reusable
  chip-flow skill. Redirects Chinese locales to `learn.zh.html`.
- `learn.zh.html` — Chinese learning path with the same structure.
- `chip-lab.html` — **Chinese-only** classroom deck for primary school
  students: 18 web slides with a focused XiangShan development model
  (three loops, S0–S6 gates, lockstep DiffTest, CI/checkpoints), the
  Open6502 mapping, a quiz bank, a mini glossary and speaker notes. No
  build step and no external JS dependencies.
- `nesearch.html` — **English default** product page for the nesearch desktop
  app: feature tour, screenshots, data sources, quick start, requirements and
  the macOS Apple Silicon download. Redirects Chinese locales to
  `nesearch.zh.html`.
- `nesearch.zh.html` — Chinese product page with the same sections.
- `nesearch.en.html` — explicit English alias for the product page.
- `index.en.html`, `docs.en.html` — explicit English aliases. They never
  auto-redirect, so old links and “force English” links keep working.
- `404.html` — bilingual static not-found page.

### Language selection

The English default pages run a small inline script before paint:

1. If `localStorage.open6502:lang` is `zh` or `en`, that explicit choice wins.
2. Otherwise, if the primary locale (`navigator.languages[0]`, falling back
   to `navigator.language`) starts with `zh` (`zh-CN`, `zh-TW`, `zh-Hans`, …),
   redirect to the Chinese page.
3. Otherwise stay on English.

The nav language switch (`data-lang-switch`) stores the choice and keeps the
current `#section` anchor, so a reader can move between
`docs.html#verification` and `docs.zh.html#verification` directly. Each page
declares `hreflang` alternates and a matching canonical URL.

### Scorecard history

The XiangShan alignment scorecard on `learn.html` / `learn.zh.html` carries a
score-history curve and a per-update log. It is **static**: `tools/scorecard-history.js`
holds the data and the SVG/table builders, and `tools/render-scorecard.js`
writes the result into both pages between the `score-history` markers. No page
script is involved, so a stale JS cache cannot hide the chart.

To add a review point: append to `HISTORY.points`, then

```sh
node site/tools/render-scorecard.js
```

and update both pages' hero number, nine-dimension table and
`../docs/scorecard-history.md`.

## Interactive WebAssembly demo

The `#play` section of both landing pages is a working GEM6502 emulator and a
macOS download strip for the packaged nesearch desktop app;
Play links jump straight to its `#emulator` card so the whole demo is visible. It
loads a ~30 KB freestanding WebAssembly build of the same core used by the
desktop player; rendering, input and audio scheduling are handled by
`assets/play/player.js`. No Emscripten runtime, no CDN, no network calls after
the page load.

| Path | Role |
| --- | --- |
| `assets/play/gem6502.wasm` | core build (CPU, PPU, APU, bus, mappers 0/1/2/3/4/7) |
| `assets/play/player.js` | Canvas, WebAudio, keyboard/gamepad/touch input, 60.0988 Hz pacing |
| `assets/play/roms/` | the six MIT-licensed test ROMs |
| `assets/css/play.css` | demo styles, scoped to `.emu*` |
| `sync-play.sh` | rebuild the wasm and refresh the three files above |

Each landing page sets two globals before loading the player:

```html
<script>
  window.GEM_PLAYER_BASE = "assets/play/";
  window.GEM_PLAYER_I18N = { running: "Running", pause: "Pause", /* … */ };
</script>
<script src="assets/play/player.js" defer></script>
```

`GEM_PLAYER_BASE` keeps the wasm and ROM URLs relative to the site root.
`GEM_PLAYER_I18N` overrides the player's UI strings: the English pages provide
an English dictionary, the Chinese page uses the built-in Chinese defaults.
Keyboard input is scoped to the demo: arrows, `P`, `R`, `M` and `Enter` are
only captured after the player has been clicked or tabbed into, so they keep
working for normal page navigation everywhere else.

The player is canonical in `GEM6502/web/`; the copies here exist because
GitHub Pages serves static files only. After changing the core, the player or
the bundled ROMs, run:

```sh
./site/sync-play.sh          # builds GEM6502/web/gem6502.wasm and copies it
```

Commit both trees. The site's `player.js` is not edited by hand; make changes
in `GEM6502/web/player.js` and re-sync.

### Checking the demo

```sh
cd site
python3 -m http.server 8765
# open http://127.0.0.1:8765/ and press Play
```

The wasm build is verified byte-for-byte against the native renderer with
`cd GEM6502 && make web-test`. In the browser, check that the overlay shows
"Click to start", the frame counter advances at ~60 fps, `P` pauses only when
the demo has focus, and the ROM selector can switch to the MMC3 titles.

## Mobile and touch

The nesearch demo (`site/nesearch/`, generated from `nesearch/ui/`) and its
browser player are built for phones as well as laptops:

| Screen | Layout |
| --- | --- |
| laptop / tablet landscape | unchanged desktop app shell; touch screens get ≥40 px hit targets |
| phone portrait (≤860 px) | single column: the sidebar becomes a drawer, the detail panel a bottom sheet, the download tray a horizontal strip, tables scroll sideways |
| phone landscape (≤560 px tall) | one-row top bar, three-column grid, tray hidden, detail slides in from the right |
| player portrait | screen above a thumb pad: 8-way D-pad, A/B, Select/Start; toolbar (pause, restart, sound, fullscreen) and fps between them |
| player landscape | screen uses the full height, the D-pad, A/B, Select/Start and toolbar move into the side margins so nothing covers the game |

The player (`nesearch/ui/play.html` + `play.js`) adds:

- pointer-based, multi-touch controls with a per-axis dead zone, so a single
  thumb can hold diagonals and press A/B at the same time;
- tap-anywhere start, one synthetic START press to skip title screens, and a
  pause card with Resume/Restart;
- auto-pause when the tab is hidden, screen wake lock while playing, and a
  fullscreen button that falls back to a CSS `immersive` class on iOS;
- save states: the wasm core serialises the machine (CPU, PPU, APU, bus,
  mapper). Two slots live in `localStorage`: a rolling **auto** state
  (every 10 s, on pause, on tab hide) and a **checkpoint** written by
  `F2` / the floppy button. `F3` / the clock button or the overlay button
  restores the checkpoint while playing and the latest auto state on a fresh
  page — including after a crash; the overlay shows both ages. On phones the
  Save/Load buttons sit above A/B in portrait and in the right margin between
  the toolbar and A/B in landscape;
- a rotate button (`L`) that enters fullscreen and locks landscape on Android
  Chrome; iOS Safari cannot lock orientation, so it shows a hint instead;
- immersive fullscreen: while fullscreen is active the page blocks browser
  shortcuts, the context/long-press menu, selection/drag/zoom, wheel and touch
  scrolling, and requests the Keyboard Lock API where available. `Esc` (or the
  fullscreen button) leaves and restores every browser default;
- `fitStage()` sizes the canvas to the space left over (integer scaling when
  it wastes less than 6%), and updates it on rotation, `visualViewport`
  resize and fullscreen changes;
- safe-area insets (`env(safe-area-inset-*)`), `100dvh`, and 16 px inputs so
  iOS does not zoom.

Keyboard (arrows/WASD, Z/X, Enter/Shift, P/R/M/F) and gamepads still work
everywhere; the thumb pad only appears for coarse pointers.

## Share buttons

Every page footer carries a share row (`data-share`): the native share sheet
where the browser supports one, X, Facebook, Reddit, Telegram, Hacker News and
“copy link”. The current `#section` is kept in the shared URL.

The row is plain `<a>` markup built from each page's canonical URL, so the
network links still work with JavaScript off. `assets/js/site.js` re-points
them at the live URL and page title, reveals the script-only native/copy
buttons, and falls back to the canonical URL on localhost so a preview never
shares `127.0.0.1`. Visible labels are localized in the markup; the toast and
native-button strings live in the `STRINGS` table in `site.js`.

To add a network, add a `data-share-network="<id>"` anchor to the footer block
on every page and a URL builder to the `TARGETS` map in `site.js`. Keep the
English and Chinese rows in sync.

## Structure

```text
site/
├── index.html          # English landing (default, auto-detects zh)
├── index.zh.html       # Chinese landing
├── index.en.html       # explicit English alias (no auto-detect)
├── docs.html           # English docs (default, auto-detects zh)
├── docs.zh.html        # Chinese docs
├── docs.en.html        # explicit English docs alias (no auto-detect)
├── learn.html          # learning path + XiangShan scorecard (default, auto-detects zh)
├── learn.zh.html       # Chinese learning path
├── chip-lab.html       # Chinese-only primary-school chip-lab slide deck
├── nesearch.html       # nesearch product page (default, auto-detects zh)
├── nesearch.zh.html    # Chinese nesearch product page
├── nesearch.en.html    # explicit English nesearch alias
├── 404.html            # bilingual not-found
├── robots.txt
├── sitemap.xml
├── sync-play.sh        # rebuild + copy the WebAssembly demo assets
├── .nojekyll
└── assets/
    ├── css/site.css
    ├── css/play.css        # styles for the in-page emulator
    ├── css/nesearch.css    # styles for the nesearch product page
    ├── css/chip-lab.css    # styles for the chip-lab web deck
    ├── chip-lab/           # OG cover for the chip-lab deck
    ├── js/site.js          # progressive enhancement only
    ├── js/chip-lab.js      # web-deck navigation, notes, overview, quiz
    ├── play/               # wasm, player.js, bundled ROMs
    ├── img/nesearch/       # product screenshots
    └── img/                # logo, favicon, screenshots, frames
```

No build step. Every page loads the Google Tag Manager container
(`GTM-WGT7D54Q`); everything else is served from the same origin. Open
`index.html` directly, or
serve the directory locally:

```sh
cd site
python3 -m http.server 8765
# http://127.0.0.1:8765/
```

## Deploy

The GitHub Actions workflow at `.github/workflows/pages.yml` uploads `site/` as
the Pages artifact on every push to `main` that touches the site. Pages must be
configured with **Build and deployment → Source: GitHub Actions**.

To deploy from a branch before merging, run the workflow manually from the
Actions tab (`workflow_dispatch`) after the workflow exists on `main`.

## Editing notes

- Keep all asset paths relative (`assets/...`, `docs.html`). The site is served
  from `https://opensiliconlabs.github.io/Open6502/`, not a domain root.
- Keep the Chinese and English pages in sync. Section IDs, `data-*` hooks,
  image paths and commands must stay identical so the language switch and
  search keep working; only human-readable copy, `lang`, `title`, meta,
  `data-group` and `data-keywords` should differ.
- When adding a section, add it to both docs pages, the sidebar, the right-hand
  table of contents, and the sitemap alternates.
- Keep copy honest: verified numbers, known limitations and licence status must
  match `README.md`, `STATUS.md` and the repository docs. If they diverge, the
  repository code and latest test results win.
- The screenshots in `assets/img/` were captured from the bundled open-source
  ROMs with the NEMU headless frontend. `frame-rtl-title.png` comes from
  `docs/images/rtl-title.png`; it is pixel-identical to the NEMU title frame.
- The site is Chinese-first. Technical terms and commands stay in English.
- Analytics lives in the GTM container `GTM-WGT7D54Q` (head snippet plus the
  noscript iframe). Keep both halves on every page; do not add other trackers.
- Root project licence is not published yet; do not add assets that require a
  different redistribution grant without checking `CONTRIBUTING.md`.
- The WebAssembly demo is rebuilt from `GEM6502/web/`; never edit
  `assets/play/player.js` in place. Run `./sync-play.sh` after core or player
  changes so the site, the standalone demo and the native renderer stay in
  agreement.
