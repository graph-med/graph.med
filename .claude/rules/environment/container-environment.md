---
description: The hosted container — the second environment this repository is worked in, beside the sbx sandbox: no Docker, its own Chromium, persistent volumes, an egress proxy, a refreshed App token.
---

# The hosted container

The second environment beside the Docker Sandbox (`sbx`, `sandbox-environment.md`,
which also says how to tell the two apart). It is a hardened container on a server
the maintainer runs; the maintainer rebuilds its image now and then. As in `sbx`,
these are properties of the host, not rules you comply with: ignoring them produces
failures, not violations. Its own description of itself, installed in the image, is
loaded beside this file and is the authority on the machine; this file says what
matters for this repository.

- **No root, and a read-only system.** There is no `sudo` and no way to get it.
  Writable and persistent are the workspace, where the repository is cloned, and the
  home directory; `/tmp` and `/var/tmp` are in memory, emptied on every restart, and
  `/tmp` is mounted `noexec`. Running processes — servers, background jobs — do not
  survive a rebuild; committed and pushed work does.
- **Tools come from the repository's manifests.** `uv`, `npm` and `cargo` install
  into the home directory, which persists, but a tool needed to build or test this
  project still belongs in a manifest here (`pyproject.toml`, `mcp/package.json`).
  System packages cannot be installed: name the package and why, and the maintainer
  adds it to the image. Do not look for a workaround.
- **No Docker, but a browser.** There is no Docker daemon and there will be none.
  Chromium is installed (`$CHROME_BIN`); start it with `$CHROMIUM_FLAGS`, which carry
  `--no-sandbox` and the proxy. `tools/screenshot.py` and `npm --prefix mcp run
  check:view` find it by themselves when no daemon answers, and drive it through
  `mcp/`'s pinned `puppeteer-core` — run `npm --prefix mcp ci` once (the
  `screenshot` skill). The installed fonts are few: `tools/screenshot-fonts.conf`
  gives the page's generic families real faces for those runs, and a glyph no
  installed face carries (an arrow, a check mark) is drawn as a box — a missing
  font package, not a page defect.
- **Egress goes through a proxy with a fixed allowlist.** A blocked domain answers
  HTTP 403 from the proxy, or fails to connect. Names on the internet do not
  resolve inside the container; the proxy resolves them, so a tool that insists on
  its own DNS fails. Report the domain and why it is needed; the maintainer widens
  the list. There is no `sbx policy` here, and no other route.
- **Nothing in here is reachable from outside.** A server you start is reached on
  `localhost` alone — with `curl` or the browser above. Bind to `127.0.0.1`; there
  is no port to publish.
- **GitHub: the same App, with a token in the environment.** Commits and pull
  requests are the bot's, as everywhere (`git-identity.md`): the git author and
  committer are preset through `GIT_AUTHOR_*` and `GIT_COMMITTER_*`. Unlike `sbx`, git
  and `gh` authenticate with a short-lived installation token of that App which the
  environment holds and refreshes by itself. Never print, copy, store or log it, never
  put it into a remote URL, and do not run `gh auth status`, which prints most of it.
- **Shell state does not carry between commands,** as in `sbx`, but there is no
  `/etc/sandbox-persistent.sh`: a command that needs a variable sets it itself.
- **Parallel sessions** work as in `sbx`: one git worktree each under
  `.claude/worktrees/`, one branch and pull request each (ADR-0002). There is no
  Docker daemon to share; a server a check starts takes a free port, and output
  paths are named after the branch.
