# Using DevReady across an organization

DevReady usually reads each project's own pins. A platform team that wants one minimum
toolchain for every repository ("Git >= 2.40, Node >= 20, Docker installed") can put that in an
**org policy** file instead of editing every project's `.devready.json`, whose keys are frozen in
1.x.

## The policy file

```json
{
  "policy_version": 1,
  "require": {"node": ">=20", "python": ">=3.11", "git": ">=2.40", "docker": "*"},
  "skip": ["platform.autocrlf"],
  "env": ["NPM_TOKEN"]
}
```

| Key | Meaning |
|---|---|
| `policy_version` | Must be `1`. |
| `require` | Tool or runtime name → version spec, or `"*"` for "installed, any version". |
| `skip` | Check ids the policy does not want reported, for every project. |
| `env` | Environment variable **names** that must be set. Values are never read. |

`require` accepts the keys DevReady knows: `git`, `node`, `npm`, `python`, `docker`, `go`, `ruby`,
`java`, `rust`, `dotnet`, `pnpm`, `yarn`, `bun`, `terraform`, `deno`, `php` and `dart`. Specs use the same version matcher as project
pins; anything it cannot parse makes the file invalid rather than guessing.

The file is strict on purpose: an unknown key, a wrong type or an unsupported spec makes the whole
file invalid, so a typo cannot silently weaken the policy.

## Run with a policy

```bash
devready check --policy org.json     # explicit path
DEVREADY_POLICY=org.json devready check   # or through the environment (the value is a path)
```

On Windows PowerShell:

```powershell
$env:DEVREADY_POLICY = "org.json"; devready check
```

A policy adds `policy.<tool>.require` results and, when `env` is used, `policy.env.required`.
Missing or too-old tools are `fail`, so the command exits `1` like any other unmet requirement. A
tool whose version cannot be read is `skip` ("not evaluated"), never `pass`.

Precedence:

- A repo's `.devready.json` **cannot** skip `policy.*` results.
- Both the policy's and the project's own `require` must be satisfied.
- The policy's own `skip` list, and `--only`/`--skip` on the command line, filter everything,
  including `policy.*`. Do not use them on policy ids in a CI run that must enforce the policy.

With `--recursive`, the policy applies to every package. Identical `policy.*` results are shown once;
a package whose own `.venv` has a different Python gets its own `policy.python.require` result.

## In CI

```yaml
- uses: Evalogical-Inc/devReady@v1   # needs 1.4.0 or later
  with:
    policy: .devready/org-policy.json
```

The Action input is passed to the CLI unchanged. To keep the policy next to the other team
configuration, commit it under `.devready/` (or any path) and reference that file.

An unreadable or invalid policy file produces one `policy.file` **ERROR** result and never prints
the file's content or its path. The other checks still run, and `check` exits `2`, so a CI job cannot
pass without its policy.

## Security

The policy is a local file with the same read rules as other project files: regular files only
(symlinks are not followed), 1 MB cap, content is only parsed as JSON and never echoed. Remote
URLs are not fetched; teams that want a central file can vendor it or download it in their CI job
before running DevReady.

`devready init --policy` prints a starter file you can edit.
