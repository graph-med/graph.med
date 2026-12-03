---
name: credential-handling
description: The agent never handles a GitHub credential — in sbx the host authenticates on its behalf, in the hosted container the environment holds and refreshes the App's token; there is nothing to find, fix, or substitute.
metadata:
  type: project
---

In `sbx` authentication happens outside the sandbox. The agent makes ordinary git and
`gh` calls and the host authenticates them; no usable credential exists inside the VM, and
the environment variable that looks like one is a placeholder. In the hosted container
(`rules/environment/container-environment.md`) the environment holds a short-lived
installation token of the same GitHub App and refreshes it by itself; git and `gh` pick it
up. Either way the agent does not handle it: it cannot leak what it never touches.

**Why:** the credential belongs to a GitHub App bot rather than to a person. A personal
token would act as the human who owns it, making the bot and the reviewer one identity
and deadlocking the review gate rather than enforcing it
([[main-branch-protection]]). The hosted container's token is that App's, so the gate is
the same in both environments.

**How to apply:** never propose obtaining, printing, storing or substituting a credential
— not `gh auth token`, not `gh auth status` (which prints most of the hosted container's
token), not a personal access token, not one embedded in a remote URL, and not one written
into a shell environment file. If authentication fails, it is a host-side matter: report
the symptom ([[push-failure-triage]]) and stop. Do not investigate where the credential
comes from; that is not the agent's business.
