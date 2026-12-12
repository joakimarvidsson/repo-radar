# repo-radar

[![CI](https://github.com/joakimarvidsson/repo-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/joakimarvidsson/repo-radar/actions/workflows/ci.yml)

Find the projects worth opening first. This local-first CLI inventories repositories,
groups likely duplicates and writes a ranked Markdown handoff for a developer or coding agent.

**Public alpha** · CLI options, scoring weights and output schemas may change.

## Try it on three synthetic projects

Use Python 3.12+ and uv. The demo scans a temporary copy with GitHub queries disabled.

```bash
git clone https://github.com/joakimarvidsson/repo-radar.git
cd repo-radar
uv sync --locked
uv run python examples/demo.py
```

| Project | Score | Suggested action |
| --- | ---: | --- |
| ledger | 61 | Inspect the Python project first |
| atlas | −6 | Keep as a candidate for the primary copy |
| atlas-copy | −6 | Compare with atlas before considering a merge |

[Generated handoff](examples/agent_handoff.md) · [Terminal recording](examples/demo.cast)
(play locally with `asciinema play examples/demo.cast`, paced for readability)

The two Node projects share a manifest name and similar folder names. Those
signals justify a comparison. Only a review of the code and Git history can
establish whether either copy contains unique work.

### Give an agent a bounded task

> Read examples/agent_handoff.md. Map /demo/workspace to examples/workspace.
> Compare atlas and atlas-copy read-only. List differences, cite the files you
> checked and explain which evidence is missing before a merge.

The [ranker](src/repo_radar/shortlist.py) adds maturity and classification signals,
rewards recent activity (+10) and test folders (+8), and penalizes duplicate
membership (−25). It selects projects in score order within estimated token and
repository limits. A tests directory alone says nothing about test quality.

### Local scan benchmark

```bash
uv run python examples/demo.py --benchmark
```

Across **five** fresh CLI processes on macOS 27.2.1 arm64 with Python 3.12.13,
median dry-run time was **3.124 s** and peak child RSS was **45.2 MiB**.
Each scan covered the same 100 synthetic two-file Node projects without Git
history. The measurement includes CLI startup and excludes tree creation.
Pairwise comparisons grow quadratically. Large histories and remote queries
need separate measurements.

### Privacy boundary

Review paths, remote URLs, repository names and packed source before sharing.
The CLI requires no model API. GitHub reconciliation can send repository names
to GitHub, SSH discovery contacts configured hosts and the Repomix fallback
can download executable code through npx. Only pack trusted projects.

## What it does

- Discovers Git repositories and repo-like folders from local roots.
- Works with zero config: `repo-radar scan`, `repo-radar handoff`, and
  `repo-radar inventory` use saved state or sensible local auto-discovery.
- Supports explicit roots such as `--root ~/projects` or broad scans such as `--root ~`.
- Suppresses obvious broad-scan noise like package caches, editor extensions,
  notebook checkpoints, generated folders, plugin marketplaces, and system folders.
- Distinguishes monorepo roots, monorepo subprojects, standalone projects, and
  container directories.
- Detects likely duplicates with explainable signals and confidence.
- Produces JSON and Markdown outputs for humans and AI agents.
- Uses Repomix as the default backend for compressed and full AI-ready repo packs.
- Optionally reconciles GitHub remotes through `gh` when it is installed and authenticated.

## Scan your own projects

Scan a specific folder:

```bash
uv run repo-radar scan --root ~/projects
uv run repo-radar handoff --root ~/projects
```

Scan your home directory with broad-scan suppression enabled:

```bash
uv run repo-radar doctor --root ~
uv run repo-radar scan --dry-run --root ~
uv run repo-radar handoff --root ~
```

Include normally suppressed cache/vendor/generated entries only when you explicitly
want to inspect them:

```bash
uv run repo-radar scan --dry-run --root ~ --include-noise
```

## Staged workflow

`repo-radar` is designed to avoid packing everything blindly:

```text
inventory -> digest -> shortlist -> full pack -> agent brief / handoff
```

Common commands:

```bash
uv run repo-radar inventory
uv run repo-radar digest
uv run repo-radar shortlist
uv run repo-radar pack
uv run repo-radar brief
uv run repo-radar handoff
```

`agent_handoff.md` is the compact AI-facing artifact. `agent_brief.md` is a fuller
summary.

## Configuration

Config is optional. Without `--config`, runtime source precedence is:

```text
CLI flags > saved local state > auto-discovery
```

Use `repo_radar.yaml` only when you want a reusable configuration:

```bash
cp examples/repo_radar.sample.yaml repo_radar.yaml
uv run repo-radar scan --config repo_radar.yaml
```

CLI overrides are usually enough:

```bash
uv run repo-radar scan --root /path/to/workspace
uv run repo-radar scan --root /path/one --root /path/two
uv run repo-radar scan --ssh user@example.invalid --ssh-root /srv/projects
```

Last-used local roots and SSH settings are saved in a local state file. The default is:

```text
~/.local/state/repo-radar/state.json
```

Set `REPO_RADAR_STATE_PATH` in tests or automation to override that location.

## Broad scans

Broad roots such as `--root ~` are allowed, but they are treated carefully.
`repo-radar` warns before broad scans, bounds traversal, and excludes noisy directories
such as:

- `.git`, `.venv`, `node_modules`, `.cache`
- `.bun`, `.npm`, `.pnpm-store`
- `.cursor`, `.vscode`, `.antigravity`
- `Library`, `Downloads`, `Movies`, `Music`, `Pictures`, `Applications`, `Trash`
- `.ipynb_checkpoints`, `.virtual_documents`
- generated `outputs`, `build`, `dist`, and `target`

The aim is to surface real user projects first. Use `--include-noise` for forensic
inspection of suppressed content.

## Monorepos and duplicates

Nested projects inside a shared Git root are treated as monorepo relationships, not
automatic duplicates. Records can be labeled as:

- `MONOREPO_ROOT`
- `MONOREPO_SUBPROJECT`
- `CONTAINER_DIRECTORY`
- `STANDALONE_PROJECT`

Duplicate clusters use explainable signals such as normalized remotes, manifest names,
README hashes/titles, top-level signatures, basename variants, and structural similarity.
Monorepo subprojects are protected from weak duplicate signals so normal app/package
layouts do not become misleading merge candidates.

## Outputs

Generated outputs live under `outputs/`:

- `repo_inventory.json`
- `repo_inventory.md`
- `repo_groups.json`
- `repo_priority_queue.json`
- `repo_digests/`
- `repo_fullpacks/`
- `agent_brief.md`
- `agent_handoff.md`

Generated output files are ignored by Git. The repository keeps only `outputs/.gitkeep`
so the output directory exists in fresh checkouts.

## GitHub reconciliation

When enabled, GitHub reconciliation parses GitHub remotes and uses `gh repo view`.
If `gh` is missing or unauthenticated, scanning still works and reconciliation fields
record why live GitHub data was unavailable.

GitHub lookup results are cached by default under:

```text
outputs/.cache/github_reconciliation.json
```

## Current limitations

- Duplicate and recommendation logic is heuristic, not a proof of repository identity.
- SSH discovery is intentionally shallow and read-only.
- Code2Prompt is not integrated yet; Repomix is the default packer.
- No PyPI package is published yet; run from source for now.
- Broad scans are tuned for practical local machines, not exhaustive filesystem forensics.

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
uv run ruff format . --check
uv run python -m compileall src tests
```

## Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md).
