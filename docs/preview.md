# Rebuild the README GIF previews

## Scene v2 bento — current README first image

The current README begins with
[`docs/images/bento-animation.gif`](images/bento-animation.gif). It is a
**360 × 223 px, 10-frame** reduced-size derivative of the independently
rendered Scene v2 example. The full demonstration is available as
[animated SVG](examples/bento/animated.svg),
[static SVG](examples/bento/static.svg), and
[self-contained HTML](examples/bento/index.html).

To rebuild the README file with Pillow after generating a trusted full GIF:

```sh
python3 ".claude/skills/animated-svg-infographics/scripts/asvg.py" build \
  .claude/skills/animated-svg-infographics/assets/examples/bento.json --out out/bento
python3 ".claude/skills/animated-svg-infographics/scripts/asvg.py" export \
  out/bento/index.html --format gif --out out/bento-full.gif --fps 5 --width 560
python3 tools/render_bento_preview.py --source out/bento-full.gif \
  --out docs/images/bento-animation.gif --force
```

This developer-only preview helper keeps 10 evenly chosen decoded frames,
reduces the width to 360, quantizes to 32 colors and adds a final hold.
It uses no additional scene renderer and requires Pillow. The committed
preview was locally regenerated **byte for byte** from its original full GIF.
Rendering from another full-GIF source or different library versions can
produce different bytes; inspect actual frames and record hashes before
updating the README. This derivative is not browser/CI certification.

## Earlier process preview — retained for Scene v1

The earlier process GIF is generated from the included process scene, the normal
SVG renderer, and the production HTML player. The repository includes the tool:

```sh
python3 -m pip install -r requirements-dev.txt
python3 tools/render_demo.py --force
```

Use Python 3.11+ for the pinned Pillow 13 documentation tool, with Node.js and
Inkscape on PATH. The installed infographic runtime still supports Python 3.10+.
The observed reference
environment uses Inkscape 1.4; the generated report records actual versions of
Inkscape, Node.js, and Pillow. Font availability and tool versions can change
rasterization/encoding, so byte-identical GIFs are not promised across hosts.

The command rebuilds `docs/examples/process/`, copies its static overview to
`docs/images/process.svg`, and writes `docs/images/process-animation.gif` plus
`process-preview.json`. Existing output requires `--force`. For an isolated check:

```sh
python3 tools/render_demo.py --docs-dir /tmp/asvg-preview
```

Use `--template architecture`, `comparison`, or `polish` to render a different
included scene. The preview tool is developer tooling outside the installable
package. The installed CLI builds SVG/HTML and optionally exports GIF
using Chromium and Pillow; MP4/video export remains out of scope.

## Method and evidence

`sample_player.cjs` runs the actual `assets/player.js` against a small DOM adapter.
The adapter supplies polyline path-length/point primitives and records the player's
styles/attributes at absolute times. It does not duplicate the timeline formulas.
`render_demo.py` applies those sampled states to the normal static SVG, converts
normalized dash lengths for Inkscape, rasterizes at 1120 pixels wide, and creates
a shared-palette GIF with Pillow.

The timeline is sampled at 25 fps (40 ms GIF frames), with an 800 ms overview hold
at the beginning and a 1600 ms final hold. The GIF loops as a README preview; the
actual SVG animation is finite and the HTML player starts with an opt-in overview.
For the four-second process scene, the preview loop is 6.4 seconds.

The tool verifies dimensions, decoded duration, and distinct frames and records
SHA-256 hashes of the scene, SVG, HTML, player, preview scripts, and resulting GIF.
It uses a fresh temporary frame directory for every run. Open decoded overview,
reveal, connection, and pulse frames to assess appearance and palette quality.

This is reproducible documentation rendering, **not Chromium execution or browser
font/animation validation**. Keep that distinction in the verification record.


## Scene v2 0.6.0 artifact notes

The [bento](examples/bento/) and [trend](examples/trend/) scene bundles
were regenerated with the 0.6.0 renderer and checked in with manifest
SHA-256 identities. The README's small bento GIF was originally generated
with 0.5.0 and is retained as a historic documentation preview, not as
a pixel-exact screenshot of the current code. Regenerate it with
`tools/render_bento_preview.py` from a freshly exported and reviewed
0.6.0 GIF when Chromium/Pillow and the whole CLI package are available.
