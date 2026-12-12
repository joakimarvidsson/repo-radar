# repo-radar Agent Handoff

Inventory: 3 repos. Shortlisted: 3.

## Scan sources

- Source mode: config
- Local roots:
  - `workspace`

## Inspect first
- 1. `/demo/workspace/ledger` (python) score 61
  Reason: +30 maturity, +14 classification confidence, +6 docs or readme, +6 project type relevance
  Action: INSPECT
- 2. `/demo/workspace/atlas` (node) score -6
  Reason: +15 maturity, +13 classification confidence, +6 project type relevance, +5 packability
  Action: KEEP
- 3. `/demo/workspace/atlas-copy` (node) score -6
  Reason: +15 maturity, +13 classification confidence, +6 project type relevance, +5 packability
  Action: DUPLICATE_OF, MERGE_CANDIDATE

## Probable duplicate clusters
- dup-001: confidence 100 basename-variant, manifest-name, manifest-similarity
  - `/demo/workspace/atlas`
  - `/demo/workspace/atlas-copy`

## Likely archive or stale repos
- `/demo/workspace/atlas` maturity 15
- `/demo/workspace/atlas-copy` maturity 15

## Likely primary / canonical repos
- `/demo/workspace/atlas` KEEP

## Merge candidates
- `/demo/workspace/atlas-copy` DUPLICATE_OF, MERGE_CANDIDATE

## Monorepo families
- None detected.

## Suppressed noise summary
- None included.

## Needs reconciliation
- No obvious GitHub reconciliation blockers.

## Recommended next commands
- `repo-radar digest`
- `repo-radar shortlist`
- `repo-radar pack`
- `repo-radar brief`
