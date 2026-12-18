# Check catalog

Every check id DevReady can emit. Ids are a public API (see [versioning.md](versioning.md)).
`devready explain <id>` prints the same text. A test fails if an id is missing from this file.
With `--recursive` the ids are the same; each result is listed under the package it came from.

| Check id | What it means |
|---|---|
| `bun.version` | Bun runtime and package manager; checked only when package.json packageManager names bun. |
| `dart.version` | Dart runtime; checked only when pubspec.yaml or .tool-versions declares it. |
| `deno.version` | Deno CLI; checked only when .dvmrc or .tool-versions pins it. |
| `disk.space` | Warns below 1 GB free where the project lives; installs and builds can fail when the disk is full. |
| `docker.backend` | Windows only, when Docker is running. Warns when Docker Desktop uses the Hyper-V engine instead of WSL 2, or is in Windows containers mode while the Dockerfile builds a Linux image. `docker info` output is never shown. |
| `docker.cli` | Shown only when the project has a Dockerfile or compose file and the docker command is missing. |
| `docker.compose.valid` | Validates compose files with `docker compose config` (local parse, no daemon needed). Output is never shown; files using include: are skipped. |
| `docker.platform` | Warns when a Dockerfile `FROM --platform=` or compose `platform:` pins another CPU architecture than the Docker host (the image runs under emulation). Read line by line; no registry lookups. |
| `docker.daemon` | The Docker CLI can exist while the daemon is stopped. Start Docker Desktop or the service. |
| `dotnet.version` | The .NET SDK; checked only when the project has a global.json or a dotnet pin. |
| `git.hooks` | pre-commit runs the project's checks before each commit, but only after `pre-commit install` has put a hook into the repository. Checked only when .pre-commit-config.yaml exists. The hooks directory is the one git itself uses (core.hooksPath is honoured), so Husky setups do not warn. The config file is never reported. |
| `git.identity` | Commits need user.name and user.email. DevReady checks they exist, never what they are. |
| `git.lfs` | Git LFS stores large files outside the repository. Checked only when .gitattributes has a filter=lfs line (comments ignored, nested .gitattributes not read). Without git-lfs, those files are checked out as small pointer files. |
| `git.version` | Git is needed to clone, branch and commit. Install: https://git-scm.com/downloads |
| `go.version` | Go toolchain; checked only when the project has a go.mod or a golang line in .tool-versions. |
| `java.version` | Java runtime; checked only when the project pins it (.java-version, .sdkmanrc, pom.xml, build.gradle or .tool-versions). |
| `node.corepack` | Corepack provides the pnpm or Yarn version that package.json packageManager pins. Checked only when packageManager names pnpm or yarn. DevReady never runs corepack enable: it warns when the manager is not on PATH (run corepack enable) or when neither Corepack nor the manager is installed. npm and Bun are not Corepack managers. |
| `node.version` | Node.js runs JavaScript tooling. Many projects pin a version; see project.node.* checks. |
| `npm.version` | npm installs JavaScript dependencies and ships with Node.js. |
| `php.version` | PHP runtime; checked only when composer.json or .tool-versions declares it. |
| `platform.autocrlf` | Windows only, in a git repo without .gitattributes. Unset core.autocrlf can flip line endings between Windows and Linux/macOS contributors. |
| `platform.wsl.version` | Windows only, when the project has a Dockerfile or compose file. Reads the default distribution's version from `wsl -l -v` and warns on WSL 1, which Docker does not support. The distribution name is never shown. |
| `platform.build_tools` | macOS/Linux, when the project has binding.gyp, setup.py, Gemfile or Cargo.toml. Native dependencies need a compiler (Xcode CLT on macOS, cc/gcc/clang and make on Linux). |
| `platform.exec_policy` | Windows only, when package.json exists. A Restricted or AllSigned PowerShell policy blocks npm.ps1 ('running scripts is disabled'). Use cmd or relax the policy for your user. |
| `platform.long_paths` | Windows only, when package.json exists. Without LongPathsEnabled, deeply nested node_modules paths can exceed 260 characters and installs fail. |
| `pnpm.version` | pnpm package manager; checked only when package.json packageManager names pnpm. |
| `project.bun.pin` | package.json packageManager pins the Bun version. |
| `project.bun.tool_versions` | .tool-versions (asdf/mise) pins Bun for this project. |
| `policy.bun.require` | The org policy file (--policy) requires bun: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.dart.require` | The org policy file (--policy) requires dart: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.deno.require` | The org policy file (--policy) requires deno: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.docker.require` | The org policy file (--policy) requires docker: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.dotnet.require` | The org policy file (--policy) requires dotnet: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.env.required` | Variable NAMES listed under env in the org policy file must be set in the environment. Values are never read. A repo's .devready.json skip cannot skip policy results. |
| `policy.file` | The org policy file given with --policy (or DEVREADY_POLICY) could not be used: missing, not a regular file, over 1 MB, or invalid. It was ignored and the run continued without it. Local paths only; URLs are never fetched. |
| `policy.git.require` | The org policy file (--policy) requires git: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.go.require` | The org policy file (--policy) requires go: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.java.require` | The org policy file (--policy) requires java: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.node.require` | The org policy file (--policy) requires node: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.npm.require` | The org policy file (--policy) requires npm: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.php.require` | The org policy file (--policy) requires php: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.pnpm.require` | The org policy file (--policy) requires pnpm: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.python.require` | The org policy file (--policy) requires python: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.ruby.require` | The org policy file (--policy) requires ruby: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.rust.require` | The org policy file (--policy) requires rust: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.terraform.require` | The org policy file (--policy) requires terraform: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `policy.yarn.require` | The org policy file (--policy) requires yarn: it must be installed and, unless the policy says "*", satisfy the given version range. A missing tool fails; a version that cannot be read is skipped (not evaluated). |
| `project.config.file` | .devready.json is optional. With unknown keys or invalid values it is ignored entirely. Run `devready init` for a starter. |
| `project.dart.pubspec` | pubspec.yaml declares the required Dart version range. A mismatch fails the check. |
| `project.dart.tool_versions` | .tool-versions (asdf/mise) pins Dart for this project. |
| `project.deno.pin` | .dvmrc pins Deno for this project. A mismatch is a warning. |
| `project.deno.tool_versions` | .tool-versions (asdf/mise) pins Deno for this project. |
| `project.dotnet.global` | global.json sdk.version pins the .NET SDK for this project. |
| `project.dotnet.tool_versions` | .tool-versions (asdf/mise) pins .NET for this project. |
| `project.env.ignored` | Warns when .env exists but git would commit it (not ignored, or already tracked). Values are never shown. |
| `project.env.keys` | Compares variable NAMES in .env.example with .env. Values are never read or shown. |
| `project.env.required` | Variable NAMES listed under env in .devready.json must be set in the environment. Values are never read. |
| `project.go.mod` | The go directive in go.mod is the minimum Go version. A lower toolchain fails the check. |
| `project.go.tool_versions` | .tool-versions (asdf/mise) pins Go for this project. |
| `project.java.gradle` | build.gradle(.kts) declares `sourceCompatibility`, `targetCompatibility`, or a Java toolchain. The installed Java must be at least that version; literal declarations only (Groovy/Kotlin is never executed, comments are ignored). |
| `project.java.maven` | pom.xml declares the Java release (`maven.compiler.release`, compiler source/target, or the compiler plugin's `release`). The installed Java must be at least that version; `${property}` is resolved only from the same file. |
| `project.java.pin` | .java-version pins Java for this project (jenv, mise). |
| `project.java.sdkman` | .sdkmanrc pins Java for SDKMAN. The vendor suffix is ignored; .java-version takes precedence. A mismatch is a warning. |
| `project.java.tool_versions` | .tool-versions (asdf/mise) pins Java for this project. |
| `project.node.config` | require.node in .devready.json is a hard requirement (fails when unmet). |
| `project.node.engines` | package.json engines.node is a hard requirement. A mismatch fails the check and npm may refuse to install. |
| `project.node.modules` | Checked when package.json lists dependencies: node_modules must exist and not be older than a lockfile. |
| `project.node.pin` | A .nvmrc/.node-version file says which Node the team uses. A mismatch is a warning; switch with nvm, fnm or mise. |
| `project.node.tool_versions` | .tool-versions (asdf/mise) pins Node for this project. |
| `project.php.composer` | composer.json declares the required PHP version range. A mismatch fails the check. |
| `project.php.tool_versions` | .tool-versions (asdf/mise) pins PHP for this project. |
| `project.pnpm.pin` | package.json packageManager pins the pnpm version (corepack enable can install it). |
| `project.pnpm.tool_versions` | .tool-versions (asdf/mise) pins pnpm for this project. |
| `project.ports.free` | Ports declared in compose files (host side), `*PORT=` lines in `.env.example`, or `--port`/`-p`/`PORT=` in `package.json` scripts, tested by connecting to localhost. A busy port may be this project already running. |
| `project.python.config` | require.python in .devready.json is a hard requirement (fails when unmet). |
| `project.python.pin` | .python-version (pyenv/uv) pins Python for this project. |
| `project.python.requires` | pyproject.toml requires-python is a hard requirement; pip refuses incompatible versions. |
| `project.python.tool_versions` | .tool-versions (asdf/mise) pins Python for this project. |
| `project.ruby.gemfile` | A literal ruby declaration in Gemfile pins Ruby when .ruby-version has no readable version. Reads quoted major.minor or major.minor.patch versions, with optional trailing comments; never evaluates Ruby. A mismatch is a warning. |
| `project.ruby.pin` | .ruby-version pins Ruby for this project (rbenv, rvm, mise). |
| `project.ruby.tool_versions` | .tool-versions (asdf/mise) pins Ruby for this project. |
| `project.rust.tool_versions` | .tool-versions (asdf/mise) pins Rust for this project. |
| `project.rust.toolchain` | rust-toolchain(.toml) pins the Rust channel. Named channels such as stable are reported as not evaluated. |
| `project.terraform.pin` | .terraform-version pins Terraform for this project. A mismatch is a warning. |
| `project.terraform.tool_versions` | .tool-versions (asdf/mise) pins Terraform for this project. |
| `project.uv.required` | required-version in uv.toml, or under [tool.uv] in pyproject.toml, says which uv the project needs; uv refuses to run otherwise. uv.toml wins when both exist. A mismatch is a warning. |
| `project.yarn.pin` | package.json packageManager pins the Yarn version (corepack enable can install it). |
| `project.yarn.tool_versions` | .tool-versions (asdf/mise) pins Yarn for this project. |
| `python.version` | The Python a developer gets in the project: .venv/venv if present, else the first python on PATH. The result names the interpreter checked. |
| `ruby.version` | Ruby interpreter; checked only when the project pins it (.ruby-version, Gemfile or .tool-versions). |
| `rust.version` | Rust compiler (rustc); checked only when the project has a rust-toolchain file or pin. |
| `tasks.just` | just runs the project's justfile recipes. Checked only when a justfile exists; the justfile itself is never read. |
| `tasks.task` | Task (go-task) runs the project's Taskfile recipes. Checked only when a Taskfile.yml or Taskfile.yaml exists; the Taskfile itself is never read. |
| `tasks.make` | make runs the project's Makefile. Checked only when a Makefile exists; the Makefile itself is never read. On Windows install make with Chocolatey, Scoop or use WSL. |
| `terraform.version` | Terraform CLI; checked only when .terraform-version or .tool-versions pins it. |
| `uv.version` | uv installs Python packages and runs tools. Checked only when the project has a uv.lock, or a required-version for uv in uv.toml or pyproject.toml. A missing uv is a warning, because the project can still be used with pip. |
| `yarn.version` | Yarn package manager; checked only when package.json packageManager names yarn. |
