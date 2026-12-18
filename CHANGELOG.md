# Changelog

## Unreleased
- New VS Code extension in `vscode/` (#45), not yet on a marketplace: status bar summary, Problems-panel diagnostics on pin files, re-run on save, `DevReady: Check` / `Explain…` / `Show fix plan` commands and an "Explain this check" quick fix. It runs `devready check --format sarif`, never runs fix commands, has no telemetry and is disabled in untrusted workspaces. `publish.yml` gains a `vscode` job for the VS Marketplace and Open VSX that is skipped without `VSCE_PAT` / `OVSX_PAT`. The CLI is unchanged.
- Standalone binaries for machines without Python (#60): each full release attaches `devready-<version>-<target>` archives for Windows x64, macOS arm64, macOS x64 and Linux x64 plus a `SHA256SUMS` file and a build attestation. Built with PyInstaller in `build-binaries.yml` and smoke-tested with no Python on PATH. Not code-signed yet. The CLI, output, exit codes and check ids are unchanged; the CLI makes no new network calls.
- New `devready export --output-dir DIR [--formats json,sarif,junit] [--recursive] [--force]` runs the checks once and writes `report.json`, `report.sarif` and `report.junit.xml` from the same results. It is the only command that writes files: fixed names inside the directory you give, no overwrite without `--force`, symlinks refused, directory created only if its parent exists, nothing written on a usage error. Exit codes match `check`. `check` output is byte-identical to before (report rendering moved into `devready/exporter.py`).
- New `devready score [--project DIR] [--only ID] [--skip ID] [--format text|json] [--badge] [--min N]`: a 0-100 readiness score (pass 1, warn 0.5, fail 0, equal weights; `skip` and `error` are not evaluated and left out, `n/a` when nothing was evaluated). `--format json` follows the new `docs/schema-score.json`, `--badge` prints a static SVG, `--min N` exits 1 below N. Derived data: the `check` report, ids and exit codes are unchanged.
- New `devready init --from-ci WORKFLOW` prints a starter `.devready.json` with `require` taken from a GitHub Actions workflow's `node-version` and `python-version` (`20` becomes `>=20`). Print-only: JSON on stdout, notes on stderr. Simple line parsing, nothing is executed or guessed: matrices, lists, `${{ }}` expressions, `lts/*`-style aliases, values that differ between jobs and reusable workflows are reported as "could not read"; `*-version-file` is reported as "already pinned by" that file. Plain `devready init` is unchanged.
- New `devready generate [--project DIR]` prints proposed `.nvmrc` (Node major), `.python-version` (Python major.minor) and `.devready.json` (`require` built from them) from the tools installed on this machine, using the same detection as `check` (the project's `.venv` for Python). Print-only: it writes nothing, never reads or replaces existing files (listed as "already exists, not replaced"), and says "not found, nothing proposed" for a missing tool. Writing the files is left to you.
- New `devready diff REFERENCE.json ACTUAL.json`: compares two saved `check --format json` reports (plain or `--recursive`) and lists only the checks that differ (regression, improvement, now/not evaluated, new, missing, details differ). Exit 1 on a new or worse failure like `--baseline`, 2 for unreadable or mismatched files. Prints only check ids, statuses and fixed words, never summary text from the files. Reads files only; `check` and `--baseline` are unchanged.
- `check` now exits `2` when the `--policy` (or `DEVREADY_POLICY`) file is missing or invalid, even if `--only`, `--skip` or `--baseline` hide the `policy.file` result.
- New `devready check --policy FILE` (also `fix --plan`; or set `DEVREADY_POLICY`) applies an org policy file (`policy_version` 1 with `require`, `skip`, `env`) on top of each project's `.devready.json`, and to every package with `--recursive` (#44). New ids `policy.<tool>.require`, `policy.env.required` and `policy.file`. A required tool that is not installed fails; one whose version cannot be read is `skip` (not evaluated). A repo's `.devready.json` `skip` cannot hide `policy.*` results. Local paths only, URLs are never fetched. Without the flag nothing changes.
- GitHub Action `policy` input, `devready init --policy` (prints a starter policy file), and a guide: [Using DevReady across an organization](docs/org-policy.md) (#44).
- Correct zero-major caret ranges: `^0.2.3` now rejects `0.3.0`, and `^0.0.3` rejects `0.0.4`. Partial and wildcard caret ranges keep their documented npm-style bounds.
- Check Terraform pins from `.terraform-version` and `.tool-versions`; warn on mismatches.
- Read Java version pins from `.sdkmanrc`, after `.java-version`, without executing SDKMAN configuration.
- Check Deno pins from `.dvmrc` and `.tool-versions`; warn on mismatches.
- Check PHP requirements from `composer.json` and pins from `.tool-versions`.
- Check Dart requirements from `pubspec.yaml` and pins from `.tool-versions`.
- Version mismatch suggestions now support PATH-visible nvm, pyenv, mise, and asdf 0.16+ for Node/Python pins, retaining fnm priority for Node. Managers are looked up but never executed; ranges keep the generic suggestion (#61).
- Add a `devready` pre-commit hook that runs `devready check` at the pre-push stage, including when no files match. Existing CLI options can be passed through `args` (#32).
- New `devready check --recursive` for monorepos (#43). Packages come from `package.json` `workspaces` and `pnpm-workspace.yaml`, or from folders with pin files up to 3 levels deep. Tool versions, git identity and disk space are checked once; pins, health, Docker files and `.devready.json` per package. Text output has a section per package, `--format json` follows the new `docs/schema-multi.json`, SARIF and JUnit name the package, and `--baseline` compares a saved `--recursive` report package by package. The GitHub Action has a `recursive` input and the MCP tool a `recursive` argument. Up to 200 packages; symlinks are never followed. Output without the flag is unchanged.
- Recursive discovery now excludes tool folders even when an explicit npm/pnpm workspace pattern targets one or a package below it, matching automatic scan behavior.
- Results list `disk.space` right after `git.identity` instead of just before the config results. Ids and statuses are unchanged.
- New `tasks.make` check: fails when the project has a `Makefile` (or `makefile`, `GNUmakefile`) and `make` is not installed. The Makefile is never read. Table-driven (`TASK_TOOLS` in `checks/tasks.py`), so other task runners are one row.
- New `tasks.just` check: fails when the project has a `justfile` (or `Justfile`, `.justfile`) and `just` is not installed. The justfile is never read.
- New `tasks.task` check: fails when the project has a `Taskfile.yml` or `Taskfile.yaml` and `task` is not installed. The Taskfile is never read.
- New `node.corepack` check: when `package.json` `packageManager` names pnpm or Yarn, warns if Corepack is missing or the manager is not on PATH (`corepack enable`). Corepack is never run to change anything; the raw `packageManager` value is never reported.
- New `uv.version` and `project.uv.required` checks: when the project has a `uv.lock`, or a uv `required-version` in `uv.toml` or `pyproject.toml`, warn if uv is missing or does not satisfy the range. Projects that declare neither get no new result (#63).
- New `git.lfs` check: fails when `.gitattributes` has a `filter=lfs` line and `git-lfs` is not installed. Only the root `.gitattributes` is read and no line is reported.
- New `git.hooks` check: warns when the project has a `.pre-commit-config.yaml` but no git hook is installed (run `pre-commit install`). Uses the hooks directory git reports, so `core.hooksPath` and worktrees work. The config file is never reported.
- New `project.java.maven` check: reads the Java target from `pom.xml` (`maven.compiler.release`, compiler source/target, or the compiler plugin's `<release>`), resolving `${property}` only from the same file, and fails when the installed Java is older. A `.java-version` or `.sdkmanrc` pin still wins (#59).
- New `project.java.gradle` check: reads `sourceCompatibility`, `targetCompatibility` and Java toolchains from `build.gradle` and `build.gradle.kts` with a literal parse (comments ignored, Groovy/Kotlin never executed) and fails when the installed Java is older. `pom.xml` wins when both declare a target (#62).
- Install with Homebrew on macOS and Linux: `brew install evalogical-inc/tap/devready` (#31). The formula lives in `Evalogical-Inc/homebrew-tap`, is built from the PyPI release, and is bumped by a PR the `homebrew` job in `publish.yml` opens after each release. DevReady itself is unchanged.

## 1.3.0 - 2026-11-04
- Fix: `python.version` now checks the Python a developer gets in the project (`.venv`/`venv`, else the first `python` on PATH) instead of the interpreter running DevReady, which under pipx is its own isolated environment. The result names the interpreter (`3.12.1 found (.venv\Scripts\python.exe)`), and Python pin checks use the same version. The check can now warn or error (no Python found, broken venv) where it used to always pass (#34).
- Docs: the GitHub Action examples pin a release tag instead of `@main`; a paste-in `AGENTS.md` snippet; links to the npm package (#35).
- New `docker.platform` check: warns when a Dockerfile `FROM --platform=` or a compose `platform:` pins a different CPU architecture than the Docker host (for example `linux/amd64` on an arm64 Mac), since the image then runs under emulation. Variables such as `$BUILDPLATFORM` are ignored; no registry lookups.
- New `docker.backend` check (Windows): warns when Docker Desktop runs on the Hyper-V engine instead of WSL 2, or is in Windows containers mode for a project that builds Linux images. Only fixed words in `docker info` are matched; its output is never shown.
- New `docker.compose.valid` check: compose files are validated with `docker compose config --quiet` when the Docker CLI is present. Only the result is reported (Compose output can contain `.env` values); files using `include:` are skipped because they may fetch remote files.
- New `platform.wsl.version` check (Windows, projects using Docker): warns when the default WSL distribution runs WSL 1, which Docker does not support. Parsed from `wsl -l -v` without relying on its localized headers; the distribution name is never shown.
- Version mismatches now suggest an exact command when the pin is a plain version and a supported version manager is on PATH (first: `fnm use --install-if-missing 20`). Managers are only looked up, never run; ranges keep the generic suggestion. Add managers in `src/devready/managers.py`.
- Internal: Node and Python pins in `checks/project.py` are now a `PINS` table like `checks/runtimes.py`, so a new pin source is one row. Output is unchanged.
- SARIF results for pin checks now carry the file that declares the pin (`package.json`, `.nvmrc`, `.python-version`, `pyproject.toml`, `go.mod`, `.devready.json`, ...) as a location, relative to the repository root when `--project` is a subdirectory, so GitHub code scanning can show them (#10). Tool-only results have no location. JSON output and `docs/schema.json` are unchanged.
- GitHub Action: new `output` input also saves the report to a file, for `upload-sarif`.
- Text output is easier to scan (#12): the title column fits the longest title, long summaries and suggestions wrap to the terminal width (80 columns when not a terminal), suggestions are marked with `->`, the status tag is coloured on a terminal (off with `NO_COLOR` or `TERM=dumb`), and a closing line counts passed, warnings and failed. JSON, JUnit, SARIF and exit codes are unchanged.

## 1.2.0 - 2026-10-26
- The ports check now reads valid port declarations from string-valued `package.json` scripts, alongside Compose and `.env.example` files.
- Read literal Ruby versions from Gemfile when .ruby-version has no readable version (#7). Mismatches warn; Gemfile code is never executed.

## 1.1.2 - 2026-10-23
- npm launcher `devready-cli` (`npx devready-cli check`): runs the PyPI release of the same version through `uvx` or `pipx`. First published by hand as 1.1.1; from 1.1.2 it is published from `publish.yml` with npm provenance.
- The npm package page shows the full project README.

## 1.1.1 - 2026-10-23
- `devready-cli` command alias, so `uvx devready-cli check` and `uvx devready-cli mcp` work without `--from`.
- `server.json` for the MCP Registry (`io.github.Evalogical-Inc/devready`).
- CI and the GitHub Action use `actions/checkout@v7` and `actions/setup-python@v7` (Node 24).

## 1.1.0 - 2026-10-23
- `check --quiet` shows only non-pass results in text output (#3). `devready --help` and `devready check --help` now list the exit codes.
- Tests: version parsing for Windows, macOS and Debian `git`/`node`/`npm` output, plus empty output, non-zero exit and timeout (#4).
- A tool whose version command exits with an error (for example `dotnet` with only a runtime installed) now reports "Version command failed" instead of "Version output not recognized".
- Version commands now get 15 seconds instead of 5, so slow Windows shims (such as `yarn.cmd`) no longer report "Could not run version command".

## 1.0.0 - 2026-10-16
- First stable release. No behaviour changes since 0.3.0.
- From here the JSON schema (v1), check ids, exit codes and `.devready.json` keys follow the stability rules in `docs/versioning.md`; breaking any of them needs 2.0.

## 0.3.0 - 2026-10-16
- Text output now shows the suggestion under each non-passing result (community PR #6, fixes #2).
- Fix: a pin file with short hostile text (e.g. `.nvmrc`, `rust-toolchain.toml`, `global.json`, `.tool-versions`) was echoed in the summary when the matching tool was not installed. Only specs the matcher fully parses are now shown. Affects 0.2.0 and earlier.
- Docs: check catalog, architecture, security model, versioning policy; CI matrix adds Python 3.11/3.12.
- Platform checks, shown only when relevant: Windows long paths, PowerShell execution policy, `core.autocrlf`; macOS Xcode CLT and Linux compiler/make for native builds.

## 0.2.0 - 2026-10-16
- `check --baseline FILE` (and `baseline:` Action input): show only results that changed since a saved JSON report.
- Optional `.devready.json` (`skip`, `require`, `env`) and `devready init` (prints a starter).

## 0.1.0 - 2026-10-16
- GitHub Action (`action.yml`) wrapping `devready check`.
- `--format junit|sarif`, `--only`/`--skip` filters, and `devready fix --plan` (suggestions only).
- Project health: `.env` not git-ignored, `node_modules` missing/older than lockfile, declared ports already in use.
- pnpm, Yarn and Bun checks when `package.json` `packageManager` names them.
- Go, Ruby, Java, Rust and .NET checks, run only when the project pins them (`go.mod`, `.ruby-version`, `.java-version`, `rust-toolchain[.toml]`, `global.json`, `.tool-versions`).

## 0.0.4 - 2026-10-16
- `python -m devready` entry point.
- Skill, `/devready:doctor` and `AGENTS.md` now fall back to `python -m devready`, `uvx`, then `pipx run`, and tell the user how to install instead of failing.
- Docs: requirements (`uv` for the plugin MCP server), no-`uv` MCP config and a troubleshooting table.

## 0.0.3 - 2026-10-16
- Add project website (https://devready-ten.vercel.app/) to package metadata.

## 0.0.2 - 2026-10-16
- Docker CLI/daemon check (only when a Dockerfile or compose file exists), `.tool-versions`, `.env.example` vs `.env` key names (values never read), git identity presence, free disk space.
- `devready explain <check_id>`.

## 0.0.1 (unreleased)
- `devready check` (text/JSON): Python, Git, Node, npm; compares `.nvmrc`, `.node-version`, `.python-version`, `package.json` engines, `pyproject.toml` requires-python.
- `devready mcp`: stdio MCP server with a read-only `check_environment` tool.
- Claude Code plugin (skill, `/devready:doctor`, MCP config) and `AGENTS.md`.
