# Rebuild the README GIF previews

## Advanced Aurora bento — current README first image (0.7.0 development)

The first README image is [`docs/images/advanced-bento-smooth.gif`](images/advanced-bento-smooth.gif).
It is a **720 × 446 px** preview sampled from the actual
[seven-panel Scene v2 HTML player](examples/bento-showcase/index.html):
a **12-second scene** sampled at **18 FPS** (217 requested states,
200 decoded GIF frames), with a 400 ms opening hold, an 1800 ms final
reading hold and an 11-frame crossfade back to the start.
Its decoded loop lasts **14.87 seconds** and the committed file uses
about **2.73 MB**, with a shared 256-color palette that reserves the vivid
Aurora accents and optimized inter-frame differences. Color fidelity takes
priority over forcing the previous 1.35-MB palette, which washed out charts
and the network. The preview has 200 decoded frames. The crossfade is documentation-only;
the standalone SVG plays once and retains its full ending state.

Rebuild from the **canonical, editable source scene**:

```sh
python3 ".claude/skills/animated-svg-infographics/scripts/asvg.py" build \
  .claude/skills/animated-svg-infographics/assets/examples/bento-showcase.json --out out/showcase
python3 tools/render_readme_showcase.py \
  --html out/showcase/index.html --out docs/images/advanced-bento-smooth.gif \
  --fps 18 --width 720
```

The developer-only preview tool depends on Playwright, Chromium and Pillow.
When sampling the wide SVG, it removes the hidden compact copy from the
**temporary preview DOM** to avoid painting duplicate animations; this does
not change the generated HTML, SVG source, or timeline. The optimized GIF
uses a deterministic palette with reserved cyan, violet, pink, gold, and mint
colors. Regenerate the GIF and inspect actual frames before committing.

It reuses the installed GIF adapter's trusted-bundle verification before
loading any HTML; it samples the **real** player's CSS animation positions
and does not implement a second interpolation engine. The run writes
`advanced-bento-smooth.preview.json` with SHA-256 identities, sampled/decoded
frames and measured time. Font rasterization and GIF encoding may differ
across browser/library versions; regenerate and inspect the actual frames
before updating checked-in files.

The previous [10-frame bento GIF](images/bento-animation.gif) is retained
as a historical comparison; it is **not** the current README first image.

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
SHA-256 identities. The earlier 10-frame bento GIF was generated with 0.5.0 and is kept
for historical comparison. The first README GIF is now regenerated
from the dedicated 0.6.1 twelve-second showcase, using the browser
sampling tool documented above.
