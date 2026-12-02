"""Git setup the project relies on (Git LFS, ...). Only the marker files are inspected."""

from __future__ import annotations

import re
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
