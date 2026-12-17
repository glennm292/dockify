# The dock contract

What a dockified workspace does, on the **desktop layout** of the workspace shell
(`system/apps/system_interface/`). The phone layout is untouched. This is the ground truth when the
patch does not apply cleanly: resolve conflicts, or re-implement, until every line below holds.

## Layout

1. **No desktop shortcut icons on the backdrop.** The backdrop shows the wallpaper and windows only.
2. **No bottom taskbar.** No launcher field, no window entries, no desktops switcher, no desktop options
   menu. The backdrop takes the full height of the screen.
3. **A fixed dock on the left edge** (`views/Dock.ts`, a `nav` labelled "Dock"): a column 56px wide
   with 36px icons and 10px gaps (theme tokens `--desk-dock-width`, `--desk-dock-icon-size`,
   `--desk-dock-gap`), outside the backdrop, so windows -- maximized and snapped included -- fill the
   space to its right and never cover it.
4. **No floating pinned entries.** The chat's floating avatar ("the blob") is gone from the desktop
   layout; the chat's pinned window itself stays (one root chat window per desktop, never closed).
5. Toasts sit at the bottom of the screen (`--desk-toast-gap`), not above a bar.
6. The presence strip (shown only when someone else is connected) sits at the bottom of the dock.
6a. The guided tour's card about the chat points at the chat's dock icon (`[data-dock] [data-dock-pinned]`), since
    no avatar is drawn; the tour's launcher row is gone with the launcher, so the tour starts only on its own.

## What the dock lists

7. First, the active desktop's shortcuts, column by column, top to bottom, as the old grid had them.
8. Then **every other installed app**, so a newly built app appears on its own, with no shortcut and no
   searching: every non-internal app run by a program of its own, by launcher rank, then name. A preview
   (no program) is not listed this way.
9. Below a divider, any other app with a window open on the desktop, so no window is ever stranded.

## What an icon does

10. **Names on hover, like the macOS dock**: a bubble to the right of the icon; no visible labels.
11. **An icon stands for the app.** A click brings back the app's window if it has one -- the front-most
    shown window, else the front-most minimized one, restoring it -- and opens one only when the app has
    none. A click on the app whose window is already in front does nothing. Enter or Space on a focused
    icon does the same.
12. The chat's icon brings back the chat's pinned window, restoring it if it was minimized.
13. A small dot beside an icon marks an app with a window open (the chat: while its pinned window is
    shown).
14. Right-click on a desktop shortcut's icon opens its shortcut menu: Open, open a new window / focus the
    last one, and change the shortcut's mode. It offers **no "Remove from desktop"** row, and the pinned
    window menu offers no "Add to desktop" / "Remove from desktop" row -- every app is in the dock anyway.
    Right-click on any other dock icon opens the element menu (reference rows).

## What keeps working, unseen

15. Desktop shortcut records, wallpapers, and desktops still exist and are still edited through
    the `workspace-layout` command (`shortcut set/move/remove`, `wallpaper`, `load`) and the shell's REST
    routes: the user asks the agent. There is no on-screen desktop settings dialog.
16. The agent's `workspace-layout open` / `focus` / `minimize` ops behave as before.

## User decisions behind it

From the chat that produced it, in order: "change the treatment of apps from items on the desktop to a
fixed left-edge dock"; "The icons could be a little smaller"; "ditch the bottom bar entirely. App
titles can appear on hover like they do on the Mac OS dock"; "Minimized windows can be reopened by
clicking the appropriate app icon again. New chats can be started from Chat. The Home icon does nothing,
and I don't care about multiple desktops."; "All created apps should appear on the doc after creation,
so that there's no searching for them needed."; drop "Remove from desktop"; "ditch the blobby desktop
avatar for chat, too".
