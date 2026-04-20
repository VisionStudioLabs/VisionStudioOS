# ops.guard

**Category:** Operations / Safety  
**Version:** 1.0  
**Philosophy:** Accident prevention, not access control. Override any warning.

## Purpose
Safety guardrails for production work. Combines /careful + /freeze:
- Warns before destructive commands
- Restricts file edits to a specific directory during debugging
- Whitelists common build artifact cleanups

## Inputs
- Command string to check (for /careful mode)
- Directory path to freeze (for /freeze mode)

## Outputs
- `guard-report.json` — check results, warnings issued, freeze status

## Dangerous Patterns (gstack /careful)
- `rm -rf` / `rm -r` — recursive delete
- `DROP TABLE` / `DROP DATABASE` / `TRUNCATE` — data loss
- `git push --force` / `git push -f` — history rewrite
- `git reset --hard` — discard commits
- `git checkout .` / `git restore .` — discard uncommitted work
- `kubectl delete` — production resource deletion
- `docker rm -f` / `docker system prune` — container/image loss

## Whitelisted (safe cleanups)
- `rm -rf node_modules` / `dist` / `.next` / `__pycache__` / `build` / `coverage`
- `docker system prune --volumes=false`

## Gate Criteria
- gate_pass = True always (guardrails are advisory, not blocking)
- Warnings are surfaced for human decision
