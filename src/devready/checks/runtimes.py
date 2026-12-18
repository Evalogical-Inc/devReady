"""Go, Ruby, Java, Rust, .NET, pnpm, Yarn, Bun: checked only when the project pins them.

Same read-only rules as project.py. Only digits/validated specs ever reach the report.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path

from devready.checks.project import _compare, _read
from devready.checks.tools import check_tool
from devready.models import Result, Status
from devready.versions import SAFE_SPEC, parse_version


def _first_version(text: str) -> str | None:
    m = re.search(r"\d+(?:\.\d+){0,2}", text.strip().split("\n", 1)[0])
    return m.group() if m else None


def _sdkman(name: str) -> Callable[[str], str | None]:
    def extract(text: str) -> str | None:
        match = re.search(
            rf"^[ \t]*{re.escape(name)}[ \t]*=[ \t]*([0-9]+(?:\.[0-9]+){{0,2}})"
            r"(?:-[A-Za-z0-9][A-Za-z0-9._-]*)?[ \t]*(?:#[^\r\n]*)?\r?$",
            text,
            re.M,
        )
        return match.group(1) if match else None

    return extract


def _composer_php(text: str) -> str | None:
    try:
        data = json.loads(text)
    except ValueError:
        return None
    requirements = data.get("require") if isinstance(data, dict) else None
    spec = requirements.get("php") if isinstance(requirements, dict) else None
    return spec if isinstance(spec, str) and SAFE_SPEC.fullmatch(spec) else None


def _pubspec_sdk(text: str) -> str | None:
    in_environment = False
    child_indent = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not in_environment:
            if re.fullmatch(r"environment:[ \t]*(?:#.*)?", line):
                in_environment = True
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            break
        if child_indent is None:
            child_indent = indent
        if indent != child_indent:
            continue
        match = re.fullmatch(r"sdk:[ \t]*(.*)", stripped)
        if not match:
            continue
        spec = match.group(1).split("#", 1)[0].strip()
        if spec.startswith(("'", '"')):
            if len(spec) < 2 or spec[-1] != spec[0]:
                return None
            spec = spec[1:-1]
        return spec if SAFE_SPEC.fullmatch(spec) else None
    return None


def _go_mod(text: str) -> str | None:
    m = re.search(r"^go\s+(\d+(?:\.\d+){1,2})", text, re.M)
    return f">={m.group(1)}" if m else None


def _gemfile(text: str) -> str | None:
    # Recognize a literal declaration only; never evaluate Ruby or return other file content.
    m = re.search(
        r"""^[ \t]*ruby[ \t]+(["'])([0-9]+(?:\.[0-9]+){1,2})\1[ \t]*(?:\#[^\r\n]*)?\r?$""",
        text,
        re.M,
    )
    return m.group(2) if m else None


_VERSION_VALUE = re.compile(r"\d+(?:\.\d+){0,2}")
_PROPERTY = re.compile(r"<([A-Za-z0-9_.-]{1,60})>\s*([^<>\s]{1,40})\s*</\1\s*>")
_PROPERTY_REF = re.compile(r"\$\{([A-Za-z0-9_.-]{1,60})\}")
_POM_RELEASE = re.compile(r"<maven\.compiler\.release>([^<]{1,200})</maven\.compiler\.release>")
_POM_SOURCE = re.compile(
    r"<maven\.compiler\.(?:source|target)>([^<]{1,200})</maven\.compiler\.(?:source|target)>"
)
_POM_PLUGIN_RELEASE = re.compile(r"<release>([^<]{1,200})</release>")
# An unclosed comment runs to the end of the file, as it would for the real parser.
_XML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)


def _java_min(value: str) -> str | None:
    """`17` -> `>=17`. Java 8 and older report themselves as 1.x, so `8` -> `>=1.8`."""
    if not _VERSION_VALUE.fullmatch(value):
        return None
    return f">=1.{value}" if value in ("5", "6", "7", "8") else f">={value}"


def _pom_java(text: str) -> str | None:
    """A pom.xml Java target as a minimum (`>=17`), or an unresolved ${property}.

    Line-based literals only: no XML parser, so no entity expansion, and a hostile file can only
    contribute a version token or nothing. Properties are resolved only within the same file;
    an unresolved `${property}` is returned untouched so `_compare` reports skip without echoing
    it. `release` is a compiler target, so a newer JDK satisfies it.
    """
    text = _XML_COMMENT.sub("", text)
    props = dict(_PROPERTY.findall(text))
    m = _POM_RELEASE.search(text) or _POM_SOURCE.search(text)
    if m is None and "maven-compiler-plugin" in text:
        m = _POM_PLUGIN_RELEASE.search(text)
    if m is None:
        return None
    value = m.group(1).strip()
    for _ in range(3):  # follow a short ${property} chain, but only inside this file
        ref = _PROPERTY_REF.fullmatch(value)
        if ref is None or ref.group(1) not in props:
            break
        value = props[ref.group(1)].strip()
    return _java_min(value) or (value if _PROPERTY_REF.fullmatch(value) else None)


_GRADLE_COMPAT = re.compile(
    r"""(?:source|target)Compatibility\s*=\s*
        (?:JavaVersion\.VERSION_(\d+)(?:_(\d+))?|["']?(\d+(?:\.\d+){0,2})["']?)
        (?![A-Za-z0-9_.])""",
    re.X,
)
# Strings are matched so that "https://..." or "**/*.java" does not start a comment.
_GRADLE_COMMENT = re.compile(
    r"""("(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|//[^\n]*|/\*.*?(?:\*/|\Z)""", re.S
)
_GRADLE_TOOLCHAIN = re.compile(r"JavaLanguageVersion\.of\(\s*(\d+(?:\.\d+){0,2})\s*\)")


def _gradle_java(text: str) -> str | None:
    """build.gradle(.kts) Java target as a minimum (`>=17`); literal declarations only.

    Groovy and Kotlin are never evaluated. Comments are stripped first so a commented-out
    declaration does not count; an unrecognized value adds no result.
    """
    text = _GRADLE_COMMENT.sub(lambda m: m.group(1) or "", text)
    m = _GRADLE_TOOLCHAIN.search(text)
    if m is not None:
        value = m.group(1)
    else:
        m = _GRADLE_COMPAT.search(text)
        if m is None:
            return None
        if m.group(1):
            value = f"{m.group(1)}.{m.group(2)}" if m.group(2) else m.group(1)
        else:
            value = m.group(3)
    return _java_min(value)


def _rust(text: str) -> str | None:
    m = re.search(r"^\s*channel\s*=\s*[\"']([^\"']*)[\"']", text, re.M)
    return m.group(1) if m else text.strip().split("\n", 1)[0] or None


def _global_json(text: str) -> str | None:
    try:
        spec = json.loads(text).get("sdk", {}).get("version")
    except (ValueError, AttributeError):
        return None
    return spec if isinstance(spec, str) else None


def _pkg_manager(name: str) -> Callable[[str], str | None]:
    def extract(text: str) -> str | None:
        try:
            value = json.loads(text).get("packageManager")
        except (ValueError, AttributeError):
            return None
        m = (
            re.fullmatch(rf"{name}@(\d+(?:\.\d+){{0,2}})(?:\+.*)?", value)
            if isinstance(value, str)
            else None
        )
        return m.group(1) if m else None

    return extract


# key -> (title, exe, version args, docs, .tool-versions name,
#         [(id, file, extractor, miss[, result title])])
RUNTIMES: dict[str, tuple] = {
    "terraform": ("Terraform", "terraform", ("version",),
              "https://developer.hashicorp.com/terraform/install", "terraform",
              [("project.terraform.pin", ".terraform-version", _first_version, Status.WARN)]),
    "deno": ("Deno", "deno", ("--version",),
              "https://docs.deno.com/runtime/getting_started/installation/", "deno",
              [("project.deno.pin", ".dvmrc", _first_version, Status.WARN)]),
    "php": ("PHP", "php", ("--version",), "https://www.php.net/downloads.php", "php",
              [("project.php.composer", "composer.json", _composer_php, Status.FAIL)]),
    "dart": ("Dart", "dart", ("--version",), "https://dart.dev/get-dart", "dart",
              [("project.dart.pubspec", "pubspec.yaml", _pubspec_sdk, Status.FAIL)]),
    "go": ("Go", "go", ("version",), "https://go.dev/doc/install", "golang",
           [("project.go.mod", "go.mod", _go_mod, Status.FAIL)]),
    "ruby": ("Ruby", "ruby", ("--version",), "https://www.ruby-lang.org/en/downloads/", "ruby",
             [("project.ruby.pin", ".ruby-version", _first_version, Status.WARN),
              ("project.ruby.gemfile", "Gemfile", _gemfile, Status.WARN)]),
    "java": ("Java", "java", ("-version",), "https://adoptium.net/", "java",
             [("project.java.pin", ".java-version", _first_version, Status.WARN),
              ("project.java.sdkman", ".sdkmanrc", _sdkman("java"), Status.WARN),
              ("project.java.maven", "pom.xml", _pom_java, Status.FAIL,
               "Java target (Maven)"),
              ("project.java.gradle", "build.gradle", _gradle_java, Status.FAIL,
               "Java target (Gradle)"),
              ("project.java.gradle", "build.gradle.kts", _gradle_java, Status.FAIL,
               "Java target (Gradle)")]),
    "rust": ("Rust", "rustc", ("--version",), "https://rustup.rs/", "rust",
             [("project.rust.toolchain", "rust-toolchain.toml", _rust, Status.WARN),
              ("project.rust.toolchain", "rust-toolchain", _rust, Status.WARN)]),
    "dotnet": ("dotnet", "dotnet", ("--version",), "https://dotnet.microsoft.com/download",
               "dotnet", [("project.dotnet.global", "global.json", _global_json, Status.WARN)]),
    # packageManager in package.json pins one manager, e.g. "pnpm@9.1.0"
    "pnpm": ("pnpm", "pnpm", ("--version",), "https://pnpm.io/installation", "pnpm",
             [("project.pnpm.pin", "package.json", _pkg_manager("pnpm"), Status.WARN)]),
    "yarn": ("Yarn", "yarn", ("--version",), "https://yarnpkg.com/getting-started/install", "yarn",
             [("project.yarn.pin", "package.json", _pkg_manager("yarn"), Status.WARN)]),
    "bun": ("Bun", "bun", ("--version",), "https://bun.sh/docs/installation", "bun",
            [("project.bun.pin", "package.json", _pkg_manager("bun"), Status.WARN)]),
}  # fmt: skip


def check_runtimes(
    root: Path, tool: Callable = check_tool, runtimes: dict[str, tuple] = RUNTIMES
) -> list[Result]:
    tv = _read(root / ".tool-versions") or ""
    tv_pins = {p[0]: p[1] for line in tv.splitlines() if len(p := line.split("#")[0].split()) >= 2}
    out: list[Result] = []
    for key, (title, exe, args, docs, tv_name, pins) in runtimes.items():
        found: list[tuple[str, str, str, Status, str]] = []
        for pin in pins:
            cid, fname, extract, miss, *name = pin
            text = _read(root / fname)
            if text is not None and (spec := extract(text)):
                found.append((cid, fname, spec, miss, name[0] if name else f"{title} pin"))
                break
        if tv_name in tv_pins:
            found.append((f"project.{key}.tool_versions", ".tool-versions", tv_pins[tv_name],
                          Status.WARN, f"{title} pin"))  # fmt: skip
        if not found:
            continue
        res, ver = tool(f"{key}.version", title, exe, docs, args)
        out.append(res)
        v = parse_version(ver) if ver else None
        out += [
            _compare(c, label, src, spec, v, miss, src, key) for c, src, spec, miss, label in found
        ]
    return out
