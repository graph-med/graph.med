# ADR-0012 — A hosted container beside the sbx sandbox

Status: accepted, 2026-12-03 (the maintainer: "Adapt the tooling and skills to your setup too. Establish it next to the sbx setup."). Amends ADR-0002 and ADR-0007 where they assume `sbx`.

## Context

The repository was written for one environment, a Docker Sandbox (`sbx`): a
microVM on a contributor's machine, only the repository mounted, a Docker daemon
inside it, the host authenticating GitHub requests. Since late 2026 work also runs
in a hosted container: a hardened container on a server, its image maintained by
the maintainer, with no Docker and no root, but its own Chromium, persistent
workspace and home volumes, an egress proxy with a fixed allowlist, and a
short-lived token of the same GitHub App refreshed in its environment.

There the two tools that need a browser — `tools/screenshot.py` and
`npm --prefix mcp run check:view` — stopped at "docker is not available". The run of
2026-12-03 (#304, #424, #451, #278, #292) drove a local Chromium by hand, from scripts
outside the repository, and measured a phone's page in a monospace face, because the
container's `sans-serif` fell back to Liberation Mono. The environment documentation
described `sbx` alone, and `git-identity.md` said no token is ever held, which is
not true there.

## Decision

- **Two environments are supported side by side**, `sbx` and the hosted container.
  Neither replaces the other; the documentation describes both and says how to tell
  them apart (`docker info` answers in `sbx`; the hosted container sets
  `$CHROMIUM_FLAGS`).
- **The tools choose the browser by themselves.** `tools/screenshot.py` and
  `mcp/test/view.js` take `--browser auto|docker|local` (`GRAPHMED_BROWSER`): Docker
  where its daemon answers, as before, else the environment's own Chromium
  (`$CHROME_BIN`, `$CHROMIUM_FLAGS`). The drivers take their paths from the spec,
  the container's by default, so both places run one driver and print one report.
- **The local browser is driven through a pinned manifest**: `puppeteer-core` is a
  devDependency of `mcp/`, beside the view check's `esbuild` and `ext-apps` (ADR-0007),
  so nothing is installed by hand. The screenshot runner reuses it rather than adding
  a second Node manifest under `tools/`.
- **The local runs carry their font configuration** (`tools/screenshot-fonts.conf`,
  through `FONTCONFIG_FILE`): the generic families map to real faces. A glyph no
  installed face carries is a missing package for the image, named, not worked around.
- **The environment is named by its kind, never by its machine**
  (`conventions/no-personal-information.md`): "the hosted container".

## Consequences

`.claude/rules/environment/` holds `container-environment.md` beside
`sandbox-environment.md`; `git-identity.md` and the memory `credential-handling` say
how each authenticates; the memory `screenshot-browser-by-environment` replaces
`screenshot-skill-needs-sbx-docker`; the `screenshot` skill, `README.md`
("Development environment"), `CLAUDE.md`, `.claude/README.md` and
`conventions/documentation.md` describe both. A change to either environment reaches
both of its descriptions. A screenshot taken in the hosted container shows symbols as
boxes until the image carries a font with those glyphs. The Docker branch of each tool
is unchanged and can be run only in `sbx`.
