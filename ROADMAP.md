# Roadmap

Principles: read-only, local-first, zero runtime dependencies, Python >= 3.10, never print env values or raw command output. Stability rules for 1.x: [docs/versioning.md](docs/versioning.md).

## Shipped (1.0.0)

- **Tools and pins:** Git, Node, npm, Python always; Docker, Go, Ruby, Java, Rust, .NET, pnpm, Yarn and Bun only when the project declares them (`.nvmrc`, `.python-version`, `engines`, `requires-python`, `go.mod`, `global.json`, `packageManager`, `.tool-versions`, ...). Full list: [docs/checks.md](docs/checks.md).
- **Project health:** `.env` not git-ignored, `node_modules` vs lockfile, declared ports in use, `.env.example` vs `.env` key names, git identity, disk space.
- **Platform:** Windows long paths, PowerShell execution policy, `core.autocrlf`; macOS Xcode CLT / Linux compiler + `make` for native builds.
- **Interfaces:** `check` (text, JSON, JUnit, SARIF; `--only`, `--skip`, `--baseline`), `fix --plan`, `init`, `explain`, `mcp`, GitHub Action, Claude Code plugin, `.devready.json`.

## After 1.0 (backlog, all additive, so 1.x minors)

**Runtimes and pins**
- [x] `uv` from `uv.lock` or `required-version` (#63).
- [ ] `pip` (needs a pin file to compare against).
- [x] `pom.xml` / `build.gradle` Java targets (#59, #62; literal declarations only).
- [x] `Gemfile` ruby version (#13; literal pins only, Gemfile code is never executed).
- [x] Table-drive the Node/Python pins in `project.py` (`PINS`), like `checks/runtimes.py`.

**Project health**
- [ ] Python dependency drift (venv present, `pip check`); held back because conda/global envs make "no venv" noisy.
- [x] Ports from `package.json` scripts, alongside compose files and `.env.example` (#11).
- [x] Docker: compose validity (`docker.compose.valid`), image platform mismatch (`docker.platform`).
- [x] WSL version (`platform.wsl.version`).
- [x] Docker Desktop backend (`docker.backend`).

**Output**
- [x] SARIF file locations, so GitHub code scanning can show findings (#10).
- [ ] Exact fix commands in `fix --plan`. Partly done: version mismatches suggest an exact command when the pin is a plain version and a supported version manager is on PATH (first: `fnm`); other suggestions are prose.
- [x] Text output readability: column alignment, wrapping, summary line (#12).

**Distribution**
- [x] Homebrew tap: `brew install evalogical-inc/tap/devready` (#31, see the README).
- [x] pre-commit hook, `.pre-commit-hooks.yaml` (#32, unreleased; see the README).
- [ ] Standalone binaries (#60): PyInstaller builds for Windows x64, macOS arm64/x64 and Linux x64 with checksums. Ticked once a release ships them.

**Quality**
- [x] Real-tool runtime tests on CI (`tests/integration/test_runtimes_real.py`), including pnpm and Bun (installed in the CI job).
- [x] GitHub Action runs on Ubuntu/Windows/macOS in CI (pass, fail, baseline and SARIF fixtures, plus multi-id `only`/`skip` with JSON assertions).
- [x] macOS/Linux compiler lookup runs for real on GitHub's Ubuntu and macOS runners (`tests/integration/`). Not covered: a machine *without* a toolchain, and Windows warning branches on a locked-down machine.

## Team features

- [x] Monorepo `--recursive` (#43): workspace discovery, machine-wide checks once and project checks per package, every output format, `--baseline`, Action `recursive` input, MCP `recursive` argument.
- [x] Org `--policy` file (#44): `devready check --policy FILE` (or `DEVREADY_POLICY`), applied to every package with `--recursive`; Action `policy` input, `init --policy`, [guide](docs/org-policy.md).
- [ ] VS Code extension (#45).
- [x] `devready export`: one run, several report formats written to a directory you name.
- [x] `devready score`: a 0-100 readiness score and SVG badge (public formula, no per-category weights).
- [x] `devready init --from-ci`: fill `require` from a GitHub Actions workflow (GitHub Actions only; other CI systems can follow).
- [x] `devready generate`: print proposed pin files from this machine (print-only; `--write` would need a maintainer decision).
- [x] `devready diff`: compare two saved JSON reports, for example CI against a laptop.

The Docker checks from the same plan have shipped. Design and PR breakdown: [docs/plans/features-5-8.md](docs/plans/features-5-8.md).

## Decided against

- A separate `doctor` command (`check` + `explain` covers it).
- A `details` result field, `--watch`, or DevReady writing any file other than the report files `devready export` creates on request (`init` and `--baseline` print or read only). Adding a result field needs `schema_version: 2`.
- Executing project code or installing software.

## Opt-in only (needs a design review first)

- Network reachability checks (registry, DB host): off by default, strict timeouts.
