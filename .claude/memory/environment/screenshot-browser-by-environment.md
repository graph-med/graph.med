---
name: screenshot-browser-by-environment
description: The screenshot skill and the view check render in the sbx sandbox's Docker container, or with the hosted container's own Chromium; a session with neither reports it and does not install a browser.
metadata:
  type: project
---

`tools/screenshot.py` and `npm --prefix mcp run check:view` drive Chromium in one of two
places (#473): a container on the `sbx` sandbox's own Docker daemon, or — in the hosted
container, which has no Docker but its own Chromium (`$CHROME_BIN`, `$CHROMIUM_FLAGS`) —
locally, through `mcp/`'s pinned `puppeteer-core`. `--browser auto` (the default) takes
Docker where `docker info` answers, the local browser otherwise; the report is the same.

**Why:** until #473 both assumed the `sbx` daemon, and a session in the hosted container
drove a local Chromium by hand, with scripts outside the repository and a page set in a
monospace face (its `sans-serif` fell back to Liberation Mono), so a width measured there
read wider than a phone's. A third kind of session — Claude Code on the web, say — may have
neither: the `docker` CLI present but no daemon that can start (it fails on a `ulimit` the
harness does not grant), and no Chromium.

**How to apply:** in the hosted container run `npm --prefix mcp ci` once and use the tools
as documented; `tools/screenshot-fonts.conf` maps the generic families to real faces, and a
glyph drawn as a box is a missing font package (name it, the maintainer adds it to the
image), not a page defect. Where neither a daemon nor a Chromium is available, the tools say
so: report it, do not install, start or download a browser, and verify what you can
without one — `tools/build.py` and the emitted HTML for structure; a visual asset rasterized
on its own (`uv run --with cairosvg …`) for its legibility, which does not replace the
overlap check on the drawn graph — and ask a person to look at the preview before calling a
`ui` package's browser check done.
