# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mechanical steps of the dockify skill. Standard library only; run from the workspace repo root.

- ``status``  is this workspace already dockified, which release is it on, which release the patch was cut from
- ``check``   would the patch apply to a tree (default: this checkout), cleanly or with conflicts
- ``apply``   apply the patch to a worktree with a three-way merge, and list any conflicted files
- ``verify``  build every frontend bundle in a worktree and run the shell's frontend checks

There is no ``run all``: the flow in SKILL.md puts a worktree, a preview, the user's confirmation, and
the atomic update apply between these steps.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
PATCH = SKILL_ROOT / "patches" / "dockify.patch"
PATCH_META = SKILL_ROOT / "patches" / "meta.json"
SHELL_FRONTEND = Path("system/apps/system_interface/frontend")
DOCK_VIEW = SHELL_FRONTEND / "src" / "views" / "Dock.ts"
TASKBAR_VIEW = SHELL_FRONTEND / "src" / "views" / "Taskbar.ts"


class DockifyError(Exception):
    """A step could not be completed."""


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def release_of(tree: Path) -> str | None:
    """The release the tree was last updated to, from docs/VERSION_HISTORY.md (its last ``minds-v`` mention)."""
    history = tree / "docs" / "VERSION_HISTORY.md"
    try:
        found = re.findall(r"minds-v\d+\.\d+\.\d+", history.read_text(encoding="utf-8"))
    except OSError:
        return None
    return found[-1] if found else None


def status(tree: Path) -> dict:
    meta = json.loads(PATCH_META.read_text(encoding="utf-8")) if PATCH_META.exists() else {}
    return {
        "dockified": (tree / DOCK_VIEW).exists() and not (tree / TASKBAR_VIEW).exists(),
        "workspace_release": release_of(tree),
        "patch_cut_from_release": meta.get("base_release"),
        "patch_files": meta.get("files"),
    }


def check(tree: Path) -> dict:
    """Whether the patch applies to ``tree`` as is, and if not, which files need a three-way merge."""
    if not PATCH.exists():
        raise DockifyError(f"no patch at {PATCH}")
    plain = _run(["git", "apply", "--check", str(PATCH)], tree)
    if plain.returncode == 0:
        return {"applies": "cleanly", "files_needing_merge": []}
    files = sorted(set(re.findall(r"error: (?:patch failed: )?([^:\s]+)", plain.stderr)))
    return {"applies": "with-conflicts", "files_needing_merge": files, "detail": plain.stderr.strip()[-2000:]}


def apply(worktree: Path) -> dict:
    """Apply the patch to ``worktree`` with a three-way merge; report what applied and what conflicted."""
    if not (worktree / ".git").exists():
        raise DockifyError(f"{worktree} is not a git worktree")
    dirty = _run(["git", "status", "--porcelain"], worktree).stdout.strip()
    if dirty:
        raise DockifyError("the worktree has uncommitted changes; commit them or start from a clean worktree")
    result = _run(["git", "apply", "--3way", "--index", str(PATCH)], worktree)
    conflicted = _run(["git", "diff", "--name-only", "--diff-filter=U"], worktree).stdout.split()
    return {
        "applied": result.returncode == 0,
        "conflicted_files": conflicted,
        "detail": (result.stderr or result.stdout).strip()[-2000:],
    }


def verify(worktree: Path) -> int:
    """Build every bundle at the npm root, then the shell frontend's typecheck, lint and unit tests."""
    steps = [
        (["npm", "ci"], worktree / "system"),
        (["npm", "run", "build"], worktree / "system"),
        (["npx", "tsc", "--noEmit"], worktree / SHELL_FRONTEND),
        (["npx", "eslint", "src/"], worktree / SHELL_FRONTEND),
        (["npx", "vitest", "run"], worktree / SHELL_FRONTEND),
    ]
    for cmd, cwd in steps:
        proc = _run(cmd, cwd)
        sys.stderr.write(f"{'ok  ' if proc.returncode == 0 else 'FAIL'} {' '.join(cmd)}\n")
        if proc.returncode != 0:
            sys.stderr.write((proc.stdout + proc.stderr)[-3000:] + "\n")
            return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "check"):
        sub.add_parser(name).add_argument("--tree", type=Path, default=Path.cwd())
    for name in ("apply", "verify"):
        sub.add_parser(name).add_argument("--worktree", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "status":
            sys.stdout.write(json.dumps(status(args.tree.resolve()), indent=2) + "\n")
        elif args.command == "check":
            sys.stdout.write(json.dumps(check(args.tree.resolve()), indent=2) + "\n")
        elif args.command == "apply":
            report = apply(args.worktree.resolve())
            sys.stdout.write(json.dumps(report, indent=2) + "\n")
            raise SystemExit(0 if report["applied"] and not report["conflicted_files"] else 2)
        else:
            raise SystemExit(verify(args.worktree.resolve()))
    except DockifyError as error:
        sys.stderr.write(f"error: {error}\n")
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
