# dockify

A skill for Minds workspaces that replaces the desktop icons, the bottom taskbar, and the floating chat
avatar with **one fixed dock on the left edge of the screen**:

- every installed app as an icon -- a newly built app appears on its own, no searching;
- names in a bubble on hover, like the macOS dock;
- a click brings back the app's window (restoring it if minimized), and opens one only when there is none;
- a small dot marks an app with a window open;
- windows, maximized ones included, fill the space beside the dock and never cover it.

## Use

Copy this folder to `.agents/skills/dockify/` in a Minds workspace and ask the agent to "dockify" the
workspace (or follow `SKILL.md`). The workspace screen is a critical app, so the skill works in an
isolated copy, shows a preview, finishes and tests the change in the background, and switches the
workspace over with a one-click "Roll back" banner.

## What's inside

```
SKILL.md                    the flow
references/contract.md      exactly what a dockified workspace does -- the ground truth when the
                            patch no longer applies cleanly
patches/dockify.patch       the complete, tested change (30 files), cut from minds-v0.12.0
patches/meta.json           the release and commit the patch was cut from
scripts/dockify.py          status | check | apply | verify
```

Verified: the patch applies cleanly to a minds-v0.12.0 workspace, and the result builds, typechecks,
lints, and passes the workspace screen's own tests.

## What the user gives up

No search field, window list, desktop switcher, desktop settings button, or chat avatar on screen --
those things are done by asking the agent instead.
