<div align="center">

<img src="https://raw.githubusercontent.com/Evalogical-Inc/devReady/main/docs/DevReady-Logo.png" alt="DevReady" width="420"/>

### "Works on my machine" - finally answered before it wastes your afternoon.

**A zero-dependency, read-only CLI that checks whether your machine actually meets a project's declared requirements, and tells you exactly what to fix.**
Built for humans, CI, and AI coding agents (Claude Code, Codex, any MCP client).

[![CI](https://github.com/Evalogical-Inc/devReady/actions/workflows/ci.yml/badge.svg)](https://github.com/Evalogical-Inc/devReady/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/devready-cli)](https://pypi.org/project/devready-cli/)
[![npm](https://img.shields.io/npm/v/devready-cli)](https://www.npmjs.com/package/devready-cli)
[![DevReady](https://img.shields.io/badge/DevReady-%E2%9C%93%20ready-2ea44f)](https://github.com/Evalogical-Inc/devReady)
[![Website](https://img.shields.io/badge/website-devready--ten.vercel.app-ff6a35)](https://devready-ten.vercel.app/)
[![Product Hunt](https://img.shields.io/badge/Product%20Hunt-DevReady-ff6154?logo=producthunt&logoColor=white)](https://www.producthunt.com/products/devready-2)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen)
![Status: stable](https://img.shields.io/badge/status-stable-green)

<br/>

<img src="https://raw.githubusercontent.com/Evalogical-Inc/devReady/main/docs/devready-demo.gif" alt="Demo of running devready check in a terminal" width="800"/>

<sub>One command, every requirement checked, exact fixes shown.</sub>

</div>

---

## What is DevReady?

DevReady is a command-line tool that tells you whether your computer is set up to work on a project. Run `devready check` inside a project folder and it:

1. **Reads** the versions the project says it needs (`.nvmrc`, `.python-version`, `package.json` engines, `pyproject.toml` requires-python).
2. **Compares** them with what is actually installed on your machine (Python, Node.js, npm, Git, and so on).
3. **Reports** PASS, WARN or FAIL for each item, with what to fix. The exit code is `1` if a requirement is unmet, so it also works in CI.

It only looks. It never installs, changes or deletes anything, makes no network calls and sends no telemetry. Fixing the problem (for example switching Node versions) is up to you.

## The problem

You clone a repo. `npm install` explodes. The README says "Node 20", your machine has 16, and the error message says nothing useful. Multiply by every new hire, student, CI runner and **AI agent** that burns tokens guessing why a build failed.

## The fix

```console
$ devready check

DevReady - Environment Check

[PASS ] Python       3.15.0 found
[PASS ] Git          2.52.0 found
[PASS ] Node.js      23.5.0 found
[PASS ] npm          11.14.1 found
[FAIL ] Node engines 23.5.0 does not satisfy package.json engines (>=99)
[WARN ] Python pin   3.15.0 does not satisfy .python-version (3.99)

4 passed, 1 warning, 1 failed
No changes were made to your system.
```

> Output above is from a real run (pins deliberately set to impossible values to show failures). Exit code `1` when a requirement is unmet, so it drops straight into CI.

## Why DevReady

| | |
|---|---|
| 🎯 **Project-aware** | Reads what *your project* declares (`.nvmrc`, `.node-version`, `.python-version`, `package.json` engines, `pyproject.toml` requires-python) and compares it to what is installed. Not just "is Node installed?" |
| 🔒 **Read-only by design** | Never installs, edits or deletes. The only files it ever writes are the reports you ask for with `devready export`. Never prints env values. No network. No telemetry. |
| 🤖 **Agent-ready** | Stable, versioned [JSON schema](docs/schema.json), a Claude Code plugin, an MCP server and `AGENTS.md`. Agents check first instead of guessing. |
| 🛡️ **Prompt-injection safe** | Output contains only parsed versions and fixed text, never raw file or command output, so a hostile `package.json` can't smuggle instructions to your agent (tested). |
| 📦 **Zero dependencies** | Pure Python standard library. Installs in a second, runs anywhere Python 3.10+ does. |
| ⚙️ **CI-friendly** | Documented exit codes, JSON output, tested on Linux, macOS and Windows in CI. |

## Who it's for

- 🧑‍🎓 **Students & bootcamp learners**: plain-language results instead of cryptic stack traces.
- 🧑‍💻 **Developers switching projects**: one command tells you what's off before you lose an hour.
- 👩‍🏫 **Maintainers & educators**: put `devready check` in your README's setup steps and cut "it doesn't work" issues.
- 🏗️ **CI & platform teams**: fail fast with a clear preflight step.
- 🤖 **AI-agent users**: give Claude Code / Codex a ground-truth environment check.

## Install

Install from [PyPI](https://pypi.org/project/devready-cli/):

```bash
pipx install devready-cli
# or run without installing:
uvx devready-cli check
```

From [npm](https://www.npmjs.com/package/devready-cli) (runs the same PyPI release through `uvx` or `pipx`, so one of them must be installed):

```bash
npx devready-cli check
```

From [Homebrew](https://brew.sh/) on macOS and Linux:

```bash
brew install evalogical-inc/tap/devready
```

**Standalone binary (no Python, Node or `uv` needed).** Each release attaches an archive per platform to the [GitHub release](https://github.com/Evalogical-Inc/devReady/releases/latest), with a `SHA256SUMS` file: `windows-x64`, `macos-arm64`, `macos-x64` and `linux-x64`. It is the same package and behaves the same (output, exit codes and check ids are unchanged); it just carries its own interpreter.

```bash
# macOS/Linux (replace VERSION and TARGET, e.g. 1.4.0 and linux-x64)
curl -LO https://github.com/Evalogical-Inc/devReady/releases/download/vVERSION/devready-VERSION-TARGET.tar.gz
curl -LO https://github.com/Evalogical-Inc/devReady/releases/download/vVERSION/SHA256SUMS
sha256sum --ignore-missing -c SHA256SUMS      # macOS: shasum -a 256 -c SHA256SUMS --ignore-missing
tar xzf devready-VERSION-TARGET.tar.gz && ./devready-VERSION-TARGET/devready check

# Windows (PowerShell): download devready-VERSION-windows-x64.zip, then
Get-FileHash devready-VERSION-windows-x64.zip -Algorithm SHA256   # compare with SHA256SUMS
Expand-Archive devready-VERSION-windows-x64.zip . ; .\devready-VERSION-windows-x64\devready.exe check
```

The binaries are built in public CI from the tagged source and are not code-signed yet. On macOS the first run may need `xattr -d com.apple.quarantine ./devready`; Windows SmartScreen may warn about an unrecognised app; and some antivirus tools flag any executable made with PyInstaller. Verify the checksum, and if your security tool blocks the file use `pipx` or `uvx` above instead.

No Python tooling yet (for example a JavaScript-only machine)? `uv` installs without Python, and `uvx` then runs DevReady with no further setup:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

uvx devready-cli check
```

From a clone (for development):

```bash
git clone https://github.com/Evalogical-Inc/devReady && cd devReady
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1    macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Usage

```bash
devready check                    # human-readable report for the current directory
devready check --quiet            # only non-pass results (text format)
devready check --project ../app   # inspect another project's pins
devready check --format json      # machine-readable (see docs/schema.json)
devready check --recursive        # monorepos: the root and every workspace package (see below)
devready explain docker.daemon    # what a check means and how to fix it
devready check --format junit     # or sarif, for CI
devready check --only project --skip project.ports   # filter by id or prefix
devready fix --plan               # suggested steps only; never runs them
devready export --output-dir reports   # run once, write report.json, report.sarif, report.junit.xml
devready score                    # one 0-100 readiness number (formula below); --badge, --format json, --min N
devready generate                 # propose .nvmrc, .python-version, .devready.json from this machine (prints only)
devready check --policy org.json  # also apply an org policy file (see below)
devready check --format json > baseline.json   # save a snapshot (commit it for a team baseline)
devready check --baseline baseline.json          # show only what changed; fail only on new/worse failures
devready diff ci.json mine.json   # compare two saved reports (CI vs this machine); reads files only
devready init > .devready.json    # optional config: skip ids, require node/python, required env names
devready init --from-ci .github/workflows/ci.yml > .devready.json   # take node/python versions from CI
devready init --policy > org.json # starter org policy file
devready mcp                      # run as an MCP server over stdio
devready --version
```

**Works in CI, fails on my machine?** Save a report on each machine (`devready check --format json > mine.json`), then run `devready diff ci.json mine.json`. It lists only the checks that differ, exits `1` on a new or worse failure, and prints only check ids and statuses, never text from the files.

| Exit code | Meaning |
|---|---|
| `0` | No blocking failures |
| `1` | A project requirement is not met |
| `2` | Invalid usage (e.g. bad `--project` path or unusable `--policy` file) |
| `3` | Internal error |

| Status | Meaning |
|---|---|
| `pass` | Requirement met |
| `warn` | Tool missing, or a soft pin (`.nvmrc`, `.python-version`) differs |
| `fail` | A hard requirement (`engines`, `requires-python`) is not met |
| `skip` | Not evaluated (tool absent, or requirement syntax not understood) |
| `error` | DevReady couldn't run the check |

### JSON output

```json
{
  "schema_version": 1,
  "results": [
    {
      "check_id": "project.node.engines",
      "title": "Node engines",
      "status": "fail",
      "summary": "23.5.0 does not satisfy package.json engines (>=99)",
      "suggestion": "Switch versions with your version manager (nvm, pyenv, mise, ...) or update the requirement.",
      "docs_url": ""
    }
  ]
}
```

### Monorepos (`--recursive`)

```bash
devready check --recursive          # the root and every workspace package
devready check --recursive --quiet  # only packages with something to report
```

```text
-- . (root) --
[PASS ] Python          3.12.1 found
[PASS ] Git             2.52.0 found
...
-- apps/web --
[FAIL ] Node engines    23.5.0 does not satisfy package.json engines (>=99)

7 passed, 1 warning, 1 failed across 4 packages
```

- **Which packages:** `package.json` `workspaces` and `pnpm-workspace.yaml` `packages:` (`dir`, `dir/*`, `dir/**`). Without either, folders up to 3 levels deep that hold a pin file (`package.json`, `pyproject.toml`, `.nvmrc`, `go.mod`, ...). `node_modules`, `.git`, `.venv`, `venv`, `dist` and `build` are skipped.
- **What runs where:** tool versions, git identity and disk space once; pins, `.env` keys, Docker files and config per package, each with its own `.devready.json`. A result about the machine (Python on PATH, Docker daemon, ...) is shown once even when several packages trigger it.
- **Output:** a text section per package. `--format json` follows [`docs/schema-multi.json`](docs/schema-multi.json): `{"schema_version": 1, "projects": [{"path": "apps/web", "results": [...]}]}`, where `"."` is the root and each `results` item has the usual shape. SARIF and JUnit name the package; `--baseline` takes a saved `--recursive` report and compares package by package.
- **Exit code** `1` when any package has a `fail`.
- **Limits:** at most 200 packages (stderr says when more were found). Only folder names made of letters, digits and `_ . @ + -` count, symlinks are never followed, and negated patterns (`!**/test/**`) are ignored.

### Readiness score

`devready score` turns a check run into one number, for dashboards, classrooms and a README badge.

- **Formula:** every evaluated check counts equally: `pass` = 1, `warn` = 0.5, `fail` = 0. Score = `round(100 * points / evaluated)` (halves round up).
- **Not evaluated:** `skip` and `error` mean DevReady could not tell, so they are left out and reported separately, never counted as passing. If nothing was evaluated the score is `n/a`, never 100.
- **Options:** `--format json` ([`docs/schema-score.json`](docs/schema-score.json); the `check` JSON is unchanged), `--badge` prints a static SVG (fixed template, no external references), `--min N` exits `1` when the score is below `N` (or `n/a`), for CI gates. Without `--min` the exit code is `0`. `--only`, `--skip` and `--project` work as in `check`.
- **Caveat:** one number hides detail. A `fail` on a check you do not need lowers it the same as one you do, and it says nothing about which checks matter. Use `devready check` for the details.
### Use the versions your CI already uses

`devready init --from-ci .github/workflows/ci.yml` prints a `.devready.json` whose `require` matches the workflow's `node-version` and `python-version` (for example `20` becomes `>=20`). Like `devready init` it only prints: JSON goes to stdout (so `> .devready.json` works) and notes about anything it could not read go to stderr.

It reads simple `key: value` lines (the standard library has no YAML parser), never runs anything, and **does not guess**. These are reported as "could not read" instead:

- version matrices and lists, and `${{ ... }}` expressions (for example `python-version: ${{ matrix.python }}`)
- aliases such as `lts/*` or `latest`
- values that differ between jobs
- `node-version-file: .nvmrc` and `python-version-file:` (reported as "already pinned by that file")
- reusable workflows (`uses: org/repo/.github/workflows/x.yml`): their versions are not read

Only GitHub Actions workflows are supported. Review the output before committing it.
### No pin files yet? Bootstrap them

On a machine where the project works, run `devready generate`. It prints a proposed `.nvmrc` (Node major, for example `22`), `.python-version` (Python `major.minor`, for example `3.12`) and a `.devready.json` whose `require` matches them. Files that already exist are listed as "already exists, not replaced" and are never read or changed. DevReady writes nothing: create the files you want with the values shown, **review them first** (they record this one machine's versions), commit them, then everyone gets `devready check` against the same pins.
### Org policy file

One file can set the minimum toolchain for every repository, instead of copying the same rules into each `.devready.json`:

```json
{
  "policy_version": 1,
  "require": { "node": ">=20", "python": ">=3.11", "git": ">=2.40", "docker": "*" },
  "skip": ["platform.autocrlf"],
  "env": ["NPM_TOKEN"]
}
```

```bash
devready check --policy org-policy.json            # or: DEVREADY_POLICY=org-policy.json devready check
devready check --policy org-policy.json --recursive  # applies to every package
```

- **`require`:** any tool DevReady knows (git, node, npm, python, docker, go, ruby, java, rust, dotnet, pnpm, yarn, bun, terraform, deno, php, dart). `"*"` means "must be installed". Results are `policy.<tool>.require`. A missing tool fails; a tool whose version can't be read is `skip` ("not evaluated"), never `pass`.
- **`skip` and `env`:** the policy's `skip` is added to the project's; `env` names must be set (values are never read), as `policy.env.required`.
- **Precedence:** policy results can't be hidden by a repo's `.devready.json` `skip`. Both the policy and the project's own `require` must be satisfied.
- **Safety:** a local file path only; URLs are never fetched (download the file in CI first). An invalid or missing file gives one `policy.file` error; the other checks still run, and `check` exits `2` so CI cannot pass without the policy. Without `--policy` nothing changes.

`devready init --policy` prints a starter file, and the GitHub Action takes a `policy:` input. Full guide: [docs/org-policy.md](docs/org-policy.md).

## Use it in CI (GitHub Actions)

```yaml
- uses: Evalogical-Inc/devReady@v1.3.0
  with:
    skip: project.ports                  # optional; also: only, format, project, recursive, policy, version
```

To show findings in GitHub code scanning, save a SARIF report and upload it. Pin findings point at the file that declares the pin (`package.json`, `.nvmrc`, `go.mod`, ...); tool-only findings have no file.

```yaml
- uses: Evalogical-Inc/devReady@v1.3.0
  with:
    format: sarif
    output: devready.sarif
  continue-on-error: true               # still upload when a requirement is unmet
- uses: github/codeql-action/upload-sarif@v4
  with:
    sarif_file: devready.sarif
```

The job fails when a declared requirement is unmet (`fail`). It installs `devready-cli` from PyPI, so flags added after your installed release (`--only`, `--skip`, junit/sarif, `recursive: true`, `policy:`) need a release that includes them; set `version:` to pin one.

## Use it with pre-commit

With [pre-commit](https://pre-commit.com/) 3.2.0+ and Python 3.10+, add this to your
`.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/Evalogical-Inc/devReady
    rev: main  # unreleased; replace with a containing release tag or full commit SHA
    hooks:
      - id: devready
        args: [--skip, disk.space]  # optional
```

The hook is unreleased; `v1.3.0` does not contain it. For a reproducible configuration,
pin a full commit SHA or a later release tag that contains `.pre-commit-hooks.yaml`.

Install the hook for pushes, then try it manually:

```bash
pre-commit install --hook-type pre-push
pre-commit run devready --all-files --hook-stage pre-push
```

It runs `devready check` from your repository root before a push, even when no files
match, and does not pass filenames to the CLI. Unmet requirements block the push.
Use `args` for existing options such as `--only`, `--skip` and `--baseline`; relative
paths are resolved from your repository root.

pre-commit installs DevReady in an isolated Python environment. DevReady checks your
project's `.venv` or `venv` Python first; without one, it uses Python on PATH, which
pre-commit sets to include the hook environment. To check a specific project Python,
create its virtual environment before running the hook. To run before commits instead, set
`stages: [pre-commit]` on the hook and install with `--hook-type pre-commit`.

## Use it in VS Code

The [`vscode/`](vscode/) folder holds a VS Code extension (not published to a marketplace yet,
see #45). It shows `DevReady: ✓` / `2 warn` / `1 fail` in the status bar, puts a diagnostic on
the pin file that is not satisfied (Problems panel), re-runs when you save a pin file, and adds
`DevReady: Check`, `Explain…` and `Show fix plan` commands. It is read-only: it shows a fix plan
but never runs it, sends no telemetry, and is disabled in untrusted workspaces.

Until it is published, build and install it from a checkout (Node 18+; needs `devready` on PATH):

```bash
cd vscode
npm ci
npm run package
code --install-extension devready.vsix
```

## Add the badge

Tell contributors your project declares its requirements and can be checked with one command. Paste this into your README:

```markdown
[![DevReady](https://img.shields.io/badge/DevReady-%E2%9C%93%20ready-2ea44f)](https://github.com/Evalogical-Inc/devReady)
```

[![DevReady](https://img.shields.io/badge/DevReady-%E2%9C%93%20ready-2ea44f)](https://github.com/Evalogical-Inc/devReady)

## Use it with AI coding agents

DevReady ships the same engine three ways, so your agent can verify the environment *before* it installs, builds or tests.

**Claude Code** - plugin with a skill, a `/devready:doctor` command and an MCP server (the MCP server needs [`uv`](https://docs.astral.sh/uv/); the rest works without it once `devready-cli` is installed):

```text
/plugin marketplace add Evalogical-Inc/devReady
/plugin install devready --marketplace Evalogical-Inc/devReady
```

**Any MCP client** (Codex, Cursor, ...) - one read-only tool, `check_environment` (optional `project` path, `recursive: true` for monorepos). Also listed in the [MCP Registry](https://registry.modelcontextprotocol.io/) as `io.github.Evalogical-Inc/devready`:

<!-- mcp-name: io.github.Evalogical-Inc/devready -->

```toml
# ~/.codex/config.toml (verify keys against your Codex version)
[mcp_servers.devready]
command = "uvx"
args = ["--from", "devready-cli", "devready", "mcp"]
```

**Anything else** - drop [`AGENTS.md`](AGENTS.md) in your repo, or copy [`skills/devready`](skills/devready/SKILL.md). Details in [docs/agents.md](docs/agents.md).

## Safety & privacy

- Fixed command lists with timeouts; no shell, no user-built commands.
- Project files are read only if regular files ≤ 1 MB (symlinks skipped) and are never executed.
- Environment variable values are never read into output. Nothing leaves your machine.
- A passing report does **not** guarantee your project builds.

See [docs/security.md](docs/security.md) for the model, [docs/versioning.md](docs/versioning.md) for what stays stable, [docs/checks.md](docs/checks.md) for every check, and [SECURITY.md](SECURITY.md) to report a vulnerability.

## Limitations

- Checks today: Python, Git (+ identity set), Node.js, npm, project pins (`.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, `package.json` engines, `pyproject.toml` requires-python), `.env.example` vs `.env` key names, Docker CLI + daemon, compose file validity and image platform (arm64 vs amd64) mismatch (only when the project has a Dockerfile/compose file), free disk space, Windows long paths, PowerShell policy, line endings, WSL version and Docker Desktop engine, macOS/Linux build tools, and (only when the project declares them) Go, Ruby, Java, Rust, .NET, pnpm, Yarn, Bun, Terraform and Deno pins, PHP and Dart requirements, the Java target in `pom.xml` or `build.gradle(.kts)`, uv when `uv.lock` or a uv `required-version` exists, `.env` not git-ignored, `node_modules` vs lockfile, Corepack when `packageManager` names pnpm or Yarn, declared ports already in use, `make` when a Makefile exists, `just` when a justfile exists, `task` when a Taskfile exists, Git LFS when `.gitattributes` uses it, and the pre-commit git hook when a pre-commit config exists.
- The version-range matcher covers common npm/PEP 440 syntax; pre-releases and exotic ranges report `skip` rather than guess.
- The Python version compared is the project's (`.venv`/`venv`, else the first `python` on PATH), and the result names the interpreter checked. DevReady does not look at other virtualenv locations (poetry, conda, pyenv shims).

## Roadmap

- [x] Docker CLI + daemon reachability, `.tool-versions`, `.env` key-name diff, disk space, git identity, `devready explain`
- [x] Port-in-use checks, more ecosystems (Go, Rust, Java, Ruby, .NET, pnpm/yarn/bun), JUnit/SARIF output, `fix --plan`, GitHub Action
- [x] `.devready.json` config, `--baseline` snapshots
- [x] Platform-specific checks (Windows, macOS/Linux build tools, WSL)
- [x] Docker compose validity, image platform, Docker Desktop engine
- [x] Exact version-switch commands in suggestions (first: `fnm`)
- [x] Monorepo `--recursive` (#43)
- [x] Org `--policy` file (#44)
- [ ] VS Code extension (#45) (see [ROADMAP.md](ROADMAP.md))
- [x] pre-commit hook (#32)
- [ ] Homebrew tap (#31)
- [ ] Standalone binaries (#60; build and release job added, ticked once a release ships them)

Have a setup problem DevReady should catch? [Open an issue](https://github.com/Evalogical-Inc/devReady/issues/new/choose). Early feedback shapes the roadmap.

## Contributing

PRs welcome, especially new read-only checks and platform fixes. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [technical plan](docs/technical-plan.md); background research is in [docs/research.md](docs/research.md). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

```bash
ruff check . && ruff format --check . && pytest
```

## About Evalogical

DevReady is built and maintained by [Evalogical](https://evalogical.com/), a software company offering AI-enabled product engineering, custom software and IT services. Need help with a product or an engineering team? [Talk to us](https://evalogical.com/contactus).

## License

[MIT](LICENSE) © Evalogical Inc

<div align="center">

If DevReady saved you an afternoon, a ⭐ helps others find it.

</div>
