---
name: dockify
description: "Replace the workspace's desktop icons, bottom taskbar, and floating chat avatar with one fixed left-edge dock: every installed app as an icon (new apps appear on their own), names in a bubble on hover like the macOS dock, a click brings back the app's window or opens one, a dot marks apps with a window open. Use when the user asks for the dock, to 'dockify' a workspace, or to bring this layout to another workspace. Applies a tested patch to the workspace shell through the critical-app careful flow (isolated copy, preview, background hardening, atomic apply with one-click roll back), and re-implements from the bundled contract wherever the patch no longer applies."
metadata:
  crystallized: true
---

# Dockify the workspace

The workspace shell (`system/apps/system_interface/`) is a **critical app**: a broken build of it is
the user's whole screen. So this skill never edits the served tree. It carries:

- `patches/dockify.patch` -- the complete, tested change (frontend, its tests, the shell's docs, and the
  few built-in skill sentences that described the taskbar), cut from the release named in
  `patches/meta.json`;
- `references/contract.md` -- exactly what a dockified workspace does. **This is the ground truth.** When
  the patch does not apply cleanly to the target workspace (its shell has moved on), resolve or
  re-implement until every line of the contract holds;
- `scripts/dockify.py` -- `status`, `check`, `apply`, `verify`.

## Step 0: is there anything to do? `[script]`

```
python3 .agents/skills/dockify/scripts/dockify.py status
```

`dockified: true` means the workspace already has the dock: stop and say so. Otherwise note the
workspace's release against the patch's; a gap is not a blocker, it just predicts conflicts.

```
python3 .agents/skills/dockify/scripts/dockify.py check
```

`applies: cleanly` or `with-conflicts` (and which files) -- this decides the handoff shape in Step 3.

## Step 1: tell the user what changes, in their words `[prose]`

Before touching anything, say plainly what they will lose and get: no desktop icons, no bottom bar (so no
search field, no window list, no desktop switcher, no desktop settings button -- those go through the
agent now), no floating chat avatar; one left-edge dock with every app, names on hover, a click brings a
window back. They confirm, or not.

## Step 2: build it in an isolated copy, show it as a preview `[script + prose]`

The shell is a critical app, so this goes through the `update-app` skill's careful flow for a critical
app; load that skill and follow its flow exactly, with slug `dockify`, doing these steps where it builds
the change:

1. Take the `editing critical app system_interface` and `editing critical app chat` leases (the change
   rebuilds every frontend bundle).
2. Make the worktree and branch `mngr/update-dockify` from `HEAD`, `uv sync --all-packages` in it.
3. Apply the patch into it:
   ```
   python3 .agents/skills/dockify/scripts/dockify.py apply --worktree data/.tasks/critical-live/update-dockify
   ```
   Exit 0: applied cleanly. Exit 2: some files conflicted (listed). Resolve each conflict so the result
   satisfies `references/contract.md` while keeping whatever the target workspace changed for its own
   reasons; where a file's shape has moved too far, re-implement that part from the contract. Never
   resolve by discarding the target's unrelated changes.
4. Build and check:
   ```
   python3 .agents/skills/dockify/scripts/dockify.py verify --worktree data/.tasks/critical-live/update-dockify
   ```
5. Commit in the worktree, boot the preview (`preview_app.py up --app system_interface --worktree ...`),
   check it privately (Playwright on the preview's port: no `[data-taskbar]`, a `nav[aria-label=Dock]`
   with the apps, a hover bubble to the right of an icon, a click restoring a minimized window), then
   `uv run --no-sync workspace-layout open system_interface-preview` to show the user. Iterate on their feedback the same way.

## Step 3: harden in the background, then go live `[script]`

On the user's approval, hand the branch to a background worker exactly as that careful flow says.
The task body's handoff shape:

- the patch applied cleanly and `verify` passed: **Harden only** -- verify the e2e suite
  (`system/apps/system_interface/imbue/system_interface/test_e2e.py`, and the chat's `test_e2e.py`,
  which drives the shell's DOM) and the review gates;
- conflicts were resolved or parts re-implemented: **Implement for real, then harden**, naming the
  files and quoting `references/contract.md` as the contract.

Include `references/contract.md` in the task body verbatim. Then go live as the careful flow says:
the freshness check, `update_self.py apply ... --keep-rollback-point`, and the teardown. Tell the user
about the banner at the top of the workspace ("Roll back" restores the old layout in one click; only
they close it). If their screen still shows the old layout afterwards, run
`uv run --no-sync system/scripts/refresh_workspace_view.py`; if it still does, ask them to reload the page.

## After it is live

- New apps need nothing: they appear in the dock on their own.
- Wallpaper, desktop names, extra desktops, and shortcut order are changed by asking the agent
  (`workspace-layout wallpaper ...`, `workspace-layout shortcut move ...`, the shell's REST routes).
- A later `update-self` that touches the shell will conflict with the dock; resolve it against
  `references/contract.md`, and re-run this skill's `verify` on the result.

## Updating this skill's patch

When the dock itself changes in a workspace that has it, re-cut the patch from that workspace: the diff
from the commit before the first dock change to the current one, limited to the dock's files, and
update `patches/meta.json` (`base_release`, `base_commit`, `files`). Keep `references/contract.md` in step
with every behavior change -- it, not the patch, is what survives a release that moves the shell -- and
`.agents/skills/dockify/README.md` (the page people see when they browse the published skill) in step with the patch's release
and file count.
