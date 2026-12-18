"""uv: checked only when the project declares it (uv.lock, or `required-version` for uv).

Two ids, like the runtimes: `uv.version` (is it installed) and `project.uv.required` (does it
satisfy the declared range). Both only warn, because the project can still be used with pip.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from devready.checks.project import _compare, _read
from devready.checks.tools import check_tool
from devready.models import Result, Status
from devready.versions import parse_version

UV_DOCS = "https://docs.astral.sh/uv/getting-started/installation/"
_REQUIRED = re.compile(r"""required-version[ \t]*=[ \t]*(?:"([^"]*)"|'([^']*)')[ \t]*(?:#.*)?""")


def _required(text: str, table: str) -> str | None:
    """`required-version` from the given TOML table ("" = top level); literal lines only."""
    # ponytail: regex instead of tomllib (3.11+) to keep 3.10 support.
    current = ""
    for line in map(str.strip, text.splitlines()):
        if line.startswith("["):
            current = line.split("#", 1)[0].strip().strip("[]").strip()
        elif current == table and (m := _REQUIRED.fullmatch(line)):
            return m.group(1) if m.group(1) is not None else m.group(2)
    return None


def check_uv(root: Path, tool: Callable = check_tool) -> list[Result]:
    spec = source = None
    # uv.toml wins over pyproject.toml in the same folder, as in uv itself.
    for name, table in (("uv.toml", ""), ("pyproject.toml", "tool.uv")):
        text = _read(root / name)
        if text is not None and (spec := _required(text, table)):
            source = name
            break
    if not spec and not (root / "uv.lock").is_file():  # never read: lockfiles can be huge
        return []
    result, version = tool("uv.version", "uv", "uv", UV_DOCS, ("--version",))
    if not spec:
        return [replace(result, file="uv.lock")]
    required = _compare(
        "project.uv.required",
        "uv required",
        source,
        spec,
        parse_version(version) if version else None,
        Status.WARN,
        source,
    )
    if required.status is Status.WARN:
        tip = "Run uv self update (or update uv the way you installed it), or change the range."
        required = replace(required, suggestion=tip)
    return [replace(result, file=source), required]
