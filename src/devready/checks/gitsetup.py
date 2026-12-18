"""Git setup the project relies on (Git LFS, ...). Only the marker files are inspected."""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from devready.checks.project import _read
from devready.checks.tools import check_tool
from devready.models import Result, Status

LFS_DOCS = "https://git-lfs.com/"
_LFS = re.compile(r"\bfilter=lfs\b")


def _uses_lfs(text: str) -> bool:
    """True when a non-comment line has filter=lfs. No line is copied anywhere."""
    return any(_LFS.search(line) for line in text.splitlines() if not line.lstrip().startswith("#"))


def check_lfs(root: Path, tool: Callable = check_tool) -> list[Result]:
    """git-lfs must be installed when .gitattributes routes files through it.

    Only the root .gitattributes is read; nested ones are not (documented limit).
    """
    text = _read(root / ".gitattributes")
    if text is None or not _uses_lfs(text):
        return []
    result, _ = tool("git.lfs", "Git LFS", "git", LFS_DOCS, ("lfs", "version"))
    if result.status is Status.WARN:  # git itself is missing; git.version reports that
        return [
            Result("git.lfs", "Git LFS", Status.SKIP, "Git is not installed", file=".gitattributes")
        ]
    if result.status is Status.ERROR and result.summary.startswith("Version command failed"):
        result = Result(
            "git.lfs",
            "Git LFS",
            Status.FAIL,
            "git-lfs is not installed; LFS files will be checked out as pointer files",
            "Install Git LFS, then run git lfs install.",
            LFS_DOCS,
        )
    return [replace(result, file=".gitattributes")]


HOOKS_DOCS = "https://pre-commit.com/#install"
_HOOK_TYPES = re.compile(
    r"^default_install_hook_types[ \t]*:[ \t]*(\[[^\]]{0,500}\]|(?:\r?\n[ \t]*-[ \t]*[\w-]+)+)",
    re.M,
)


def _git_hooks_dir(root: Path, run: Callable) -> Path | None:
    """The hooks directory git itself would use (honours core.hooksPath and worktrees)."""
    p = run(["git", "rev-parse", "--git-path", "hooks"], root)
    if p is None or p.returncode != 0:
        return None
    line = (p.stdout or "").strip().splitlines()
    if not line:
        return None
    path = Path(line[0])
    return path if path.is_absolute() else root / path


def _run_git(argv: list[str], cwd: Path) -> subprocess.CompletedProcess | None:
    if shutil.which(argv[0]) is None:
        return None
    try:
        return subprocess.run(
            argv, cwd=cwd, capture_output=True, text=True, timeout=10, errors="replace"
        )
    except (subprocess.TimeoutExpired, OSError):
        return None


def check_hooks(root: Path, run: Callable = _run_git) -> list[Result]:
    """A .pre-commit-config.yaml is useless until `pre-commit install` put a hook in place."""
    config = ".pre-commit-config.yaml"
    text = _read(root / config)
    if text is None:
        return []
    cid, title = "git.hooks", "Git hooks"
    hooks = _git_hooks_dir(root, run)
    if hooks is None:
        return [
            Result(
                cid, title, Status.SKIP, "Not a git repository or git is unavailable", file=config
            )
        ]
    m = _HOOK_TYPES.search(text)
    names = re.findall(r"[a-z][a-z-]*", m.group(1)) if m else []
    wanted = [n for n in names if (hooks / n).is_file()] if names else []
    if (hooks / "pre-commit").is_file() or wanted:
        return [Result(cid, title, Status.PASS, "pre-commit hook installed", file=config)]
    return [
        Result(
            cid,
            title,
            Status.WARN,
            "pre-commit config found but the git hook is not installed",
            "Run pre-commit install.",
            HOOKS_DOCS,
            config,
        )
    ]
