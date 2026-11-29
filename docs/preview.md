# Rebuild the README GIF

The first README image is generated from the included process scene, the normal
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
package; the installed CLI still exports SVG/HTML, not GIF or video.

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
