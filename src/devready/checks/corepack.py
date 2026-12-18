"""Corepack: package.json pins pnpm or Yarn through `packageManager`, which Corepack provides.

Corepack is never run to enable anything or to read its state: "enabled" is judged by whether the
named manager is on PATH. Only the validated manager name is ever reported, never the raw value.
"""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from devready.checks.project import _read
from devready.checks.tools import check_tool
from devready.models import Result, Status
from devready.versions import safe_token

COREPACK_DOCS = "https://nodejs.org/api/corepack.html"
# Corepack manages these; npm ships with Node and Bun is not a Corepack manager.
MANAGED = ("pnpm", "yarn")
_PM = r"(npm|pnpm|yarn|bun)@\d+(?:\.\d+){0,2}(?:\+[A-Za-z0-9.]+)?"


def _manager(root: Path) -> str | None:
    text = _read(root / "package.json")
    if text is None:
        return None
    try:
        value = json.loads(text).get("packageManager")
    except (ValueError, AttributeError):
        return None
    m = safe_token(value, _PM)
    return m.group(1) if m and m.group(1) in MANAGED else None


def check_corepack(
    root: Path, tool: Callable = check_tool, which: Callable = shutil.which
) -> list[Result]:
    name = _manager(root)
    if name is None:
        return []
    cid, title, file = "node.corepack", "Corepack", "package.json"
    if which("corepack") is None:
        if which(name) is not None:  # installed directly: Corepack is not needed
            return []
        return [
            Result(
                cid,
                title,
                Status.WARN,
                f"package.json uses {name} but neither Corepack nor {name} is installed",
                "Corepack ships with Node 14.19 to 24; on newer Node run npm i -g corepack, "
                "then corepack enable.",
                COREPACK_DOCS,
                file,
            )
        ]
    result, _ = tool(cid, title, "corepack", COREPACK_DOCS, ("--version",))
    if result.status is not Status.PASS:
        return [replace(result, file=file)]
    if which(name) is None:
        return [
            Result(
                cid,
                title,
                Status.WARN,
                f"Corepack found but {name} is not on PATH",
                "Run corepack enable.",
                COREPACK_DOCS,
                file,
            )
        ]
    return [replace(result, summary=f"{result.summary}; {name} is on PATH", file=file)]
