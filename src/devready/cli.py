from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import textwrap
from collections import Counter
from pathlib import Path

from devready import __version__
from devready.baseline import diff, load_baseline, load_project_baselines
from devready.exporter import ExportError, render
from devready.formats import fix_plan
from devready.models import Result, Status
from devready.runner import matches, run_checks, run_recursive

EXIT_OK, EXIT_FAILED, EXIT_USAGE, EXIT_INTERNAL = 0, 1, 2, 3


EXIT_CODES = """exit codes (check):
  0  no blocking failures
  1  a project requirement is not met
  2  invalid usage or unusable --policy file
  3  internal error"""

EXPORT_EXIT_CODES = """DevReady writes only the report files you ask for, inside --output-dir.
exit codes (export):
  0  files written, no blocking failures
  1  files written, a project requirement is not met
  2  invalid usage (unknown format, existing file without --force, unsafe --output-dir)
     or unusable --policy file
  3  internal error"""

SCORE_EXIT_CODES = """exit codes (score):
  0  score printed (and at or above --min, if given)
  1  --min was given and the score is below it, or is n/a (nothing evaluated)
  2  invalid usage or unusable --policy file
  3  internal error"""

DIFF_EXIT_CODES = """exit codes (diff):
  0  no check is a new or worse failure in ACTUAL
  1  a check is a new or worse failure in ACTUAL
  2  a file is not a readable report, or invalid usage"""


_COLORS = {
    Status.PASS: "32",
    Status.WARN: "33",
    Status.FAIL: "1;31",
    Status.SKIP: "2",
    Status.ERROR: "35",
}
_TAG = 8  # len("[WARN ] ")


def _use_color(stream=None, env=None) -> bool:
    stream, env = stream or sys.stdout, os.environ if env is None else env
    if env.get("NO_COLOR") or env.get("TERM") == "dumb" or not stream.isatty():
        return False
    if sys.platform != "win32":
        return True
    try:  # Windows 10+ consoles need ANSI escapes switched on
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle, mode = kernel32.GetStdHandle(-11), ctypes.c_uint32()
        return bool(
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            and kernel32.SetConsoleMode(handle, mode.value | 4)
        )
    except (AttributeError, OSError):
        return False


def _width(stream=None) -> int:
    stream = stream or sys.stdout
    return max(shutil.get_terminal_size().columns, 40) if stream.isatty() else 80


def _sarif_base(project: str) -> str:
    # SARIF uris resolve against the repository root, which is the working directory in CI
    try:
        rel = Path(project).resolve().relative_to(Path.cwd().resolve())
    except ValueError:  # project outside the working directory: keep project-relative uris
        return ""
    return "" if rel == Path(".") else rel.as_posix()


def _tally(results: list[Result]) -> str:
    n = Counter(r.status for r in results)
    parts = [
        f"{n[Status.PASS]} passed",
        f"{n[Status.WARN]} warning{'s' * (n[Status.WARN] != 1)}",
        f"{n[Status.FAIL]} failed",
    ]
    if n[Status.SKIP]:
        parts.append(f"{n[Status.SKIP]} skipped")
    if n[Status.ERROR]:
        parts.append(f"{n[Status.ERROR]} error{'s' * (n[Status.ERROR] != 1)}")
    return ", ".join(parts)


def _text(results: list[Result], quiet: bool = False, width: int = 80, color: bool = False) -> str:
    return _sections_text([("", results)], quiet, width, color)


def _sections_text(
    projects: list[tuple[str, list[Result]]],
    quiet: bool = False,
    width: int = 80,
    color: bool = False,
) -> str:
    """Text report. A non-empty path (from --recursive) starts its own section."""
    shown = [(p, [r for r in rs if not (quiet and r.status is Status.PASS)]) for p, rs in projects]
    shown = [(p, rs) for p, rs in shown if rs or not p]  # --quiet: drop packages with only passes
    col = max((len(r.title) for _, rs in shown for r in rs), default=0)
    indent = _TAG + col + 1
    narrow = width - indent < 30  # too little room beside the title: summary goes on its own lines

    def wrap(text: str, first: int, rest: int) -> list[str]:
        return textwrap.wrap(
            text,
            width,
            initial_indent=" " * first,
            subsequent_indent=" " * rest,
            break_on_hyphens=False,
        )

    lines = ["DevReady - Environment Check", ""]
    for path, rs in shown:
        if path:
            if lines[-1]:
                lines.append("")
            lines.append(f"-- {'. (root)' if path == '.' else path} --")
        for r in rs:
            tag = f"[{r.status.value.upper():<5}]"
            if color:
                tag = f"\033[{_COLORS[r.status]}m{tag}\033[0m"
            if narrow:
                body = _TAG
                lines += [f"{tag} {r.title}", *wrap(r.summary, body, body)]
            else:
                body = indent
                summary = wrap(r.summary, body, body) or [""]
                lines += [f"{tag} {r.title:<{col}} {summary[0].lstrip()}".rstrip(), *summary[1:]]
            if r.status is not Status.PASS and r.suggestion:
                lines += wrap(f"-> {r.suggestion}", body, body + 3)
    tally = _tally([r for _, rs in projects for r in rs])
    if projects and projects[0][0]:
        tally += f" across {len(projects)} packages"
    lines += ["", tally, "No changes were made to your system."]
    return "\n".join(lines)


def _percent(value: str) -> int:
    if not value.isdigit() or int(value) > 100:
        raise argparse.ArgumentTypeError("must be a whole number from 0 to 100")
    return int(value)


def _selected(check_id: str, only: list[str], skip: list[str]) -> bool:
    return (not only or matches(check_id, only)) and not matches(check_id, skip)


def _load_baseline(path: Path, recursive: bool) -> dict[str, dict[str, Status]] | None:
    """Package path -> (check_id -> status); a single-project report is the one path ""."""
    if recursive:
        return load_project_baselines(path)
    single = load_baseline(path)
    return None if single is None else {"": single}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="devready",
        description=__doc__,
        epilog=EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"devready {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser(
        "check",
        help="run read-only environment checks",
        epilog=EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    check.add_argument("--format", choices=["text", "json", "junit", "sarif"], default="text")
    check.add_argument(
        "--baseline", metavar="FILE", help="saved --format json report; show only what changed"
    )
    check.add_argument(
        "--quiet", action="store_true", help="text format: show only non-pass results"
    )
    check.add_argument(
        "--recursive",
        action="store_true",
        help="also check each workspace package (package.json workspaces, pnpm-workspace.yaml, "
        "else folders with pin files up to 3 levels deep); JSON: docs/schema-multi.json",
    )
    fix = sub.add_parser("fix", help="print suggested fixes (never runs them)")
    fix.add_argument("--plan", action="store_true", help="required: list steps without running")
    export = sub.add_parser(
        "export",
        help="run the checks once and write json, sarif and junit reports to a directory",
        epilog=EXPORT_EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    export.add_argument("--output-dir", required=True, metavar="DIR", help="where to write")
    export.add_argument(
        "--formats",
        default="json,sarif,junit",
        help="comma-separated: json,sarif,junit (files: report.json, report.sarif, "
        "report.junit.xml)",
    )
    export.add_argument("--force", action="store_true", help="overwrite existing report files")
    export.add_argument("--recursive", action="store_true", help="also check workspace packages")
    score = sub.add_parser(
        "score",
        help="a 0-100 readiness score (pass 1, warn 0.5, fail 0; skip/error not counted)",
        epilog=SCORE_EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    score.add_argument("--format", choices=["text", "json"], default="text")
    score.add_argument("--badge", action="store_true", help="print a static SVG badge instead")
    score.add_argument(
        "--min", type=_percent, metavar="N", help="exit 1 if the score is below N (0-100)"
    )
    generate = sub.add_parser(
        "generate", help="propose .nvmrc, .python-version and .devready.json (prints only)"
    )
    generate.add_argument("--project", default=".", help="project directory")
    diffp = sub.add_parser(
        "diff",
        help="compare two saved `check --format json` reports (reads files only)",
        epilog=DIFF_EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    diffp.add_argument("reference", help="saved report to compare against (for example from CI)")
    diffp.add_argument("actual", help="saved report to compare (for example from this machine)")
    explain = sub.add_parser("explain", help="explain what a check id means")
    explain.add_argument("check_id")
    init = sub.add_parser("init", help="print a starter .devready.json (does not write it)")
    init_from = init.add_mutually_exclusive_group()
    init_from.add_argument(
        "--policy", action="store_true", help="print a starter org policy file instead"
    )
    init_from.add_argument(
        "--from-ci",
        metavar="WORKFLOW",
        help="fill `require` from a GitHub Actions workflow file (node-version, python-version)",
    )
    sub.add_parser("mcp", help="run as an MCP server over stdio")
    policy_help = (
        "org policy file (local path; or set DEVREADY_POLICY): extra requirements for this run"
    )
    for p in (check, fix, export, score):
        p.add_argument("--policy", metavar="FILE", help=policy_help)
        p.add_argument("--project", default=".", help="directory whose version pins to compare")
        p.add_argument("--only", action="append", default=[], metavar="ID", help="check id/prefix")
        p.add_argument("--skip", action="append", default=[], metavar="ID", help="check id/prefix")

    try:
        args = parser.parse_args(argv)
    except SystemExit as e:  # argparse exits 2 on bad usage, 0 on --help/--version
        return int(e.code or 0)

    if args.command == "mcp":
        from devready.mcp_server import serve

        return serve()

    if args.command == "init" and args.from_ci:
        from devready.fromci import WorkflowError, load, parse
        from devready.fromci import render as render_config

        try:
            require, notes = parse(load(Path(args.from_ci)))
        except WorkflowError as e:
            print(f"devready: {e}", file=sys.stderr)
            return EXIT_USAGE
        print(
            render_config(require)
        )  # stdout stays valid JSON; what could not be read goes to stderr
        for note in notes:
            print(f"devready: {note}", file=sys.stderr)
        return EXIT_OK

    if args.command == "init":
        from devready.checks.config import TEMPLATE
        from devready.checks.policy import TEMPLATE as POLICY_TEMPLATE

        print(POLICY_TEMPLATE if args.policy else TEMPLATE)
        return EXIT_OK

    if args.command == "diff":
        from devready.diffcmd import diff_reports

        out = diff_reports(Path(args.reference), Path(args.actual))
        if out is None:
            print(
                "devready: both files must be readable devready JSON reports of the same kind "
                "(plain or --recursive)",
                file=sys.stderr,
            )
            return EXIT_USAGE
        print(out[0])
        return EXIT_FAILED if out[1] else EXIT_OK

    if args.command == "explain":
        from devready.explain import EXPLANATIONS

        text = EXPLANATIONS.get(args.check_id)
        if text is None:
            print(f"devready: unknown check id; known: {', '.join(EXPLANATIONS)}", file=sys.stderr)
            return EXIT_USAGE
        print(text)
        return EXIT_OK

    if args.command == "fix" and not args.plan:
        print(
            "devready: fix only supports --plan (DevReady never changes your system)",
            file=sys.stderr,
        )
        return EXIT_USAGE

    export_targets = None
    if args.command == "export":
        from devready.exporter import parse_formats, plan

        try:  # validate before running any checks
            formats = parse_formats(args.formats)
            export_targets = plan(Path(args.output_dir), formats, args.force)
        except ExportError as e:
            print(f"devready: {e}", file=sys.stderr)
            return EXIT_USAGE

    root = Path(args.project)
    if not root.is_dir():
        print(f"devready: not a directory: {args.project}", file=sys.stderr)
        return EXIT_USAGE
    if args.command == "generate":
        from devready.generate import propose
        from devready.generate import render as render_proposal

        try:
            entries = propose(root)
        except Exception as e:  # noqa: BLE001 - last-resort guard; never leak raw output
            print(f"devready: internal error ({type(e).__name__})", file=sys.stderr)
            return EXIT_INTERNAL
        print(render_proposal(entries))
        return EXIT_OK

    policy, policy_error = None, None
    if policy_path := (args.policy or os.environ.get("DEVREADY_POLICY")):
        from devready.checks.policy import load_policy

        policy, policy_error = load_policy(Path(policy_path))  # local files only, never a URL
    # (path, results) pairs: one per package with --recursive, else one with path "".
    recursive = getattr(args, "recursive", False)  # `fix` has no --recursive
    try:
        projects, found = (
            run_recursive(root, policy) if recursive else ([("", run_checks(root, policy))], 1)
        )
    except Exception as e:  # noqa: BLE001 - last-resort guard; never leak raw output
        print(f"devready: internal error ({type(e).__name__})", file=sys.stderr)
        return EXIT_INTERNAL
    if policy_error:  # one error; the run continued without the policy
        projects[0][1].append(policy_error)
    if found > len(projects):
        print(f"devready: found {found} packages; checked the first {len(projects)}.",
              file=sys.stderr)  # fmt: skip

    projects = [(p, [r for r in rs if _selected(r.check_id, args.only, args.skip)])
                for p, rs in projects]  # fmt: skip

    if args.command == "fix":
        print(fix_plan(projects[0][1]))
        return EXIT_OK

    if export_targets is not None:
        from devready.exporter import write

        base = _sarif_base(args.project)
        texts = {fmt: render(fmt, projects, recursive, base) for fmt, _ in export_targets}
        try:
            written = write(export_targets, texts)
        except (ExportError, OSError) as e:
            print(f"devready: {e if isinstance(e, ExportError) else 'could not write files'}",
                  file=sys.stderr)  # fmt: skip
            return EXIT_USAGE
        print(f"Wrote {len(written)} report{'s' * (len(written) != 1)} from one run:")
        for path in written:
            print(f"  {path}")
        if policy_error:  # same rule as `check`: CI must not pass unenforced
            print(f"devready: {policy_error.summary}", file=sys.stderr)
            return EXIT_USAGE
        failed = any(r.status is Status.FAIL for _, rs in projects for r in rs)
        return EXIT_FAILED if failed else EXIT_OK

    if args.command == "score":
        from devready.score import badge, compute, text

        if args.badge and args.format == "json":
            print("devready: --badge prints an SVG; it cannot be combined with --format json",
                  file=sys.stderr)  # fmt: skip
            return EXIT_USAGE
        data = compute(projects[0][1])
        if args.badge:
            print(badge(data["score"]))
        elif args.format == "json":
            print(json.dumps(data, indent=2))
        else:
            print(text(data))
        if policy_error:  # a score without the policy must not pass a --min gate
            print(f"devready: {policy_error.summary}", file=sys.stderr)
            return EXIT_USAGE
        if args.min is not None and (data["score"] is None or data["score"] < args.min):
            return EXIT_FAILED
        return EXIT_OK

    regressed = None
    if args.baseline:
        base = _load_baseline(Path(args.baseline), recursive)
        if base is None:
            kind = "--recursive " if recursive else ""
            print(f"devready: baseline is not a readable devready {kind}JSON report",
                  file=sys.stderr)  # fmt: skip
            return EXIT_USAGE
        total = sum(len(rs) for _, rs in projects)
        compared = [(p, *diff(rs, base.get(p, {}))) for p, rs in projects]
        projects = [(p, changed) for p, changed, _ in compared]
        regressed = any(worse for *_, worse in compared)
        shown = sum(len(rs) for _, rs in projects)
        print(f"Compared with baseline: {shown} of {total} changed.", file=sys.stderr)
    results = [r for _, rs in projects for r in rs]
    if args.format == "text":
        print(_sections_text(projects, args.quiet, _width(), _use_color()))
    else:
        print(render(args.format, projects, recursive, _sarif_base(args.project)))
    if policy_error:  # CI must not pass unenforced, whatever --only/--skip/--baseline hide
        return EXIT_USAGE
    if regressed is not None:  # with a baseline only a new or worse FAIL breaks the build
        return EXIT_FAILED if regressed else EXIT_OK
    return EXIT_FAILED if any(r.status is Status.FAIL for r in results) else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
