"""Task runners (make, ...): the tool must be installed when the project has its marker file.

Only the marker file's existence is checked; its content is never read or reported.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from devready.checks.tools import check_tool
from devready.models import Result, Status

# (check id, title, executable, version args, docs, marker files). Fixed argv only.
TASK_TOOLS: list[tuple] = [
    (
        "tasks.make",
        "make",
        "make",
        ("--version",),
        "https://www.gnu.org/software/make/",
        ("Makefile", "makefile", "GNUmakefile"),
    ),
    (
        "tasks.just",
        "just",
        "just",
        ("--version",),
        "https://github.com/casey/just#installation",
        ("justfile", "Justfile", ".justfile"),
    ),
    (
        "tasks.task",
        "Task",
        "task",
        ("--version",),
        "https://taskfile.dev/installation/",
        ("Taskfile.yml", "Taskfile.yaml", "taskfile.yml", "taskfile.yaml"),
    ),
]


def _has_marker(root: Path, names: tuple[str, ...]) -> str | None:
    for name in names:
        path = root / name
        if path.is_file() and not path.is_symlink():
            return name
    return None


def check_tasks(
    root: Path, tool: Callable = check_tool, table: list[tuple] = TASK_TOOLS
) -> list[Result]:
    out: list[Result] = []
    for cid, title, exe, args, docs, markers in table:
        marker = _has_marker(root, markers)
        if marker is None:
            continue
        result, _ = tool(cid, title, exe, docs, args)
        if result.status is Status.WARN:  # not found on PATH: the project needs it
            result = Result(
                cid,
                title,
                Status.FAIL,
                f"{marker} found but {exe} is not installed",
                f"Install {title}, then rerun devready check.",
                docs,
            )
        out.append(replace(result, file=marker))
    return out
