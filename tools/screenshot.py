#!/usr/bin/env python3
"""Screenshot a page of the built site in a headless browser (the `screenshot` skill).

    uv run tools/screenshot.py pomgat-lv-1.0                       # a view: the folded start, 1280×900
    uv run tools/screenshot.py pomgat-lv-1.0 --phone               # 390×844 at device scale 2
    uv run tools/screenshot.py pomgat-lv-1.0 --dark                # the dark theme (prefers-color-scheme: dark)
    uv run tools/screenshot.py pomgat-lv-1.0 --do toggle=concepts/leberresektion \\
        --do open=statements/drainage-komplexe-leberresektion-optional --out /tmp/graph.med/screenshots/liver.png
    uv run tools/screenshot.py pomgat-lv-1.0 --phone --do open=statements/drainage-komplexe-leberresektion-optional --do graph
    uv run tools/screenshot.py statements/tap-block-mic-kolorektal --phone --full   # any page, the whole scrolled page
    uv run tools/screenshot.py /                                   # the index
    uv run tools/screenshot.py / --phone --do open=views/pomgat-lv-1.0   # the index, a guideline's box selected (a tap opens its graph)
    uv run tools/screenshot.py / --do key=Tab --do key=Tab --do key=Tab --do key=Enter  # keys, as a keyboard presses them

The page is a site path: a view id, an entity page (statements/<id>, concepts/<id>, axes/<id>,
sources/<id>, …), or / for the index; a trailing slash and index.html may be left out.

The page is rendered by Chromium, driven by tools/screenshot.js so that the layout can settle
before the capture, in one of two places — whichever the environment has (.claude/rules/environment/):
- docker: the sbx sandbox has no browser and cannot download one, but runs a Docker daemon whose
  image pulls pass the proxy; Chromium runs inside a container (zenika/alpine-chrome:with-puppeteer,
  which bundles Node and Puppeteer). The site is built into a temporary directory with base path /site/
  and copied in; nothing is installed in the sandbox and nothing is mounted.
- local: the hosted container has no Docker but its own Chromium ($CHROME_BIN, started with
  $CHROMIUM_FLAGS), driven through mcp/'s pinned puppeteer-core (`npm --prefix mcp ci` once). The site
  is built the same way and served on a free port of localhost for the run; tools/screenshot-fonts.conf
  gives the page's generic font families real faces where the system maps them to a monospace one.
--browser auto (the default) takes docker when its daemon answers, local otherwise. The report is the
same either way. Actions run in order
before the capture. A view page takes every one; the index takes open=<view id> (select a
guideline's box), a path view (<view-id>/sequence/<statement>) open=<statement id or step:<n>>
(select a box or a step), and both sheet, graph, key=<key> and wait; any other page key=<key> and wait. An action
the page does not take fails before anything runs, naming itself and what the page takes.
The actions: by=<grouping> (choose the grouping: "" for the view's first, section for the
chapters, or an axis id),
toggle=<concept id> (fold or unfold that patient group; under an axis the junction id in full,
j:<value>:<concept id>),
fold=<question node id> (fold or unfold everything below that question, e.g.
q:j:concepts/leberresektion:population), open=<entity id> (deep link: unfold and select),
section=<number> (chapter filter), search=<text>, facet=<kind>, step=<n> (n steps through the
matches, back when negative), chapters (open the chapter panel), chapters-scroll=<px> (scroll its
list), legend (collapse or expand the legend), all (every patient group open), fit (fit what is
open), back (the back button, pressed once: the view before the last change), call=<tool>[:<json>] (a session tool,
called as an assistant calls it, window.graphmed.agent.call; its answer, its size in bytes and what it says go into the
report, with "over" where an answer to default arguments passes the size docs/publication.md §8 states),
graph and sheet (bring the graph or the sheet into view: on a phone
a selection waits in a peek strip, which sheet raises and graph lowers; elsewhere the page scrolls to
it), key=<key> (a key pressed as a keyboard presses it — Tab, Enter, Escape, with modifiers joined by
+ as in Shift+Tab — to check that a control is reached and works without a pointer), wait=<ms>. --full captures
the whole scrolled page instead of the viewport. --dark renders the page in the dark theme: the graph
reads its colours from the stylesheet once, when drawn, so the theme is emulated before the
page loads rather than switched by an action. On a page with a graph the runner prints how many
elements are shown, the zoom, how many of the nodes and answers the last fit framed lie wholly in the
visible canvas, naming each that does not — the mechanical half of "what a fit frames is in view, whole" —,
and how many pairs of nodes and answers overlap — the mechanical half of "nothing overlaps"; on every page, whether it is wider than the viewport — the mechanical half of "the page
fits a phone" —, any page error, and where the focus is when it is not on the page itself (what the
keys reached: the element, its words, whether it is pressed).
The container name and the output directory default to the current branch, so that
sessions working in parallel (one git worktree each, ADR-0002 and the
process-work-package skill) on the one Docker daemon do not remove each other's container or PNG;
a local run takes a free port, so parallel runs do not meet there either.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGE = "zenika/alpine-chrome:with-puppeteer"
DRIVER = Path(__file__).resolve().parent / "screenshot.js"
FONTS = Path(__file__).resolve().parent / "screenshot-fonts.conf"
PUPPETEER = ROOT / "mcp" / "node_modules" / "puppeteer-core"


def run(*cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


def branch_slug() -> str:
    """The current branch as a name Docker and a path accept; 'main' when there is none."""
    try:
        name = run("git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "main"
    except (subprocess.CalledProcessError, FileNotFoundError):
        name = "main"
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", name).strip("-.") or "main"


def docker_answers() -> bool:
    """Whether a Docker daemon answers here: the sbx sandbox has one, the hosted container none."""
    if shutil.which("docker") is None:
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


def local_chromium() -> str | None:
    """The environment's own Chromium: $CHROME_BIN where the environment names it, else one on the PATH."""
    for name in (os.environ.get("CHROME_BIN"), "chromium", "chromium-browser"):
        if name and (shutil.which(name) or Path(name).is_file()):
            return shutil.which(name) or name
    return None


def browser_of(choice: str) -> str:
    """docker or local: as asked, or for auto whichever the environment has; an error names what is missing."""
    if choice in ("auto", "docker") and docker_answers():
        return "docker"
    if choice == "docker":
        raise SystemExit("error: no Docker daemon answers here; the docker browser needs the sbx sandbox's (try --browser local)")
    if local_chromium() is None:
        raise SystemExit("error: neither a Docker daemon nor a local Chromium is available (.claude/rules/environment/)")
    if not (PUPPETEER / "package.json").is_file():
        raise SystemExit("error: the local browser drives Chromium through mcp/'s puppeteer-core: run `npm --prefix mcp ci` once")
    return "local"


def serve(directory: Path) -> http.server.ThreadingHTTPServer:
    """The built site on a free port of localhost, for as long as the run takes."""
    handler = functools.partial(Quiet, directory=str(directory))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("page", help="site path: a view id (pomgat-lv-1.0), an entity page (statements/<id>), or / for the index")
    ap.add_argument("--out", type=Path, default=None, help="PNG to write (default /tmp/graph.med/screenshots/<branch>/<page>.png)")
    ap.add_argument("--size", default="1280x900", help="viewport WxH (default 1280x900)")
    ap.add_argument("--phone", action="store_true", help="390x844 at device scale 2, touch")
    ap.add_argument("--full", action="store_true", help="capture the whole scrolled page, not only the viewport")
    ap.add_argument("--dark", action="store_true", help="the dark theme (emulates prefers-color-scheme: dark before the page loads)")
    ap.add_argument("--do", action="append", default=[], metavar="ACTION", help="an action before the capture; repeatable, in order")
    ap.add_argument("--name", default=None, help="container name (default shot-<branch>)")
    ap.add_argument("--browser", choices=("auto", "docker", "local"), default=os.environ.get("GRAPHMED_BROWSER", "auto"),
                    help="docker (the sbx sandbox's daemon), local (the environment's own Chromium), or auto (default: docker where it answers)")
    ap.add_argument("--preview", type=int, default=None, metavar="N", help="build as the preview of pull request N (the strip above the header)")
    args = ap.parse_args(argv)

    browser = browser_of(args.browser)
    branch = branch_slug()
    path = re.sub(r"(^|/)index\.html$", "", args.page.strip()).strip("/")
    file = f"{path}/index.html" if path else "index.html"
    stem = path.replace("/", "-") or "index"
    out = args.out or Path("/tmp/graph.med/screenshots") / branch / f"{stem}{'-phone' if args.phone else ''}{'-dark' if args.dark else ''}{'-full' if args.full else ''}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    args.name = args.name or f"shot-{branch}"
    width, height = (390, 844) if args.phone else map(int, args.size.lower().split("x"))
    spec = {"file": file, "width": width, "height": height, "phone": args.phone, "dark": args.dark, "full": args.full,
            "actions": [a.split("=", 1) if "=" in a else [a, ""] for a in args.do]}

    if browser == "local":
        return local(args, spec, file, out)
    if not run("docker", "images", "-q", IMAGE).stdout.strip():
        print(f"pulling {IMAGE} (once per sandbox) …", file=sys.stderr)
        subprocess.run(["docker", "pull", "--quiet", IMAGE], check=True)

    with tempfile.TemporaryDirectory(prefix="graph.med-site-") as tmp:
        site = built(tmp, args)
        if ".." in Path(file).parts or not (site / file).is_file():
            print(f"error: no page {args.page!r} in the built site", file=sys.stderr)
            return 1
        subprocess.run(["docker", "rm", "-f", args.name], capture_output=True)
        run("docker", "create", "--name", args.name, "--entrypoint", "node", IMAGE, "/driver.js", json.dumps(spec))
        try:
            run("docker", "cp", str(site), f"{args.name}:/site")
            run("docker", "cp", str(DRIVER), f"{args.name}:/driver.js")
            started = subprocess.run(["docker", "start", "-a", args.name], text=True, capture_output=True)
            if started.returncode != 0:
                print(started.stdout + started.stderr, file=sys.stderr)
                return started.returncode
            run("docker", "cp", f"{args.name}:/tmp/shot.png", str(out))
        finally:
            subprocess.run(["docker", "rm", "-f", args.name], capture_output=True)
        info = started.stdout.strip()
    print(f"{out}  ({info})")
    return 0


def built(tmp: str, args) -> Path:
    """The site built into tmp with base path /site/ — as the docker run builds it."""
    site = Path(tmp) / "site"
    build = [sys.executable, str(ROOT / "tools" / "build.py"), "--base", "/site/", "--out", str(site)]
    subprocess.run(build + (["--preview", str(args.preview)] if args.preview else []), check=True, capture_output=True)
    return site


def local(args, spec: dict, file: str, out: Path) -> int:
    """The run beside the environment's own Chromium: the site served on localhost, the driver run by this Node."""
    with tempfile.TemporaryDirectory(prefix="graph.med-site-") as tmp:
        site = built(tmp, args)
        if ".." in Path(file).parts or not (site / file).is_file():
            print(f"error: no page {args.page!r} in the built site", file=sys.stderr)
            return 1
        srv = serve(Path(tmp))
        try:
            spec = {**spec, "root": f"http://localhost:{srv.server_address[1]}/site/", "out": str(out),
                    "puppeteer": str(PUPPETEER), "executable": local_chromium(),
                    "args": ["--disable-gpu", "--hide-scrollbars", *shlex.split(os.environ.get("CHROMIUM_FLAGS", ""))]}
            env = {**os.environ, "FONTCONFIG_FILE": str(FONTS)}
            started = subprocess.run(["node", str(DRIVER), json.dumps(spec)], text=True, capture_output=True, env=env)
        finally:
            srv.shutdown()
    if started.returncode != 0:
        print(started.stdout + started.stderr, file=sys.stderr)
        return started.returncode
    print(f"{out}  ({started.stdout.strip()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
