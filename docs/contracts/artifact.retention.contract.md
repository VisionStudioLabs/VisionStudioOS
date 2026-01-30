# Artifact Retention Contract

**Version:** v1.0  
**Status:** IMMUTABLE  
**Effective:** 2026-01-29

## Contract Terms

### Retention Rules
- **Run History:** Keep last 10 runs only
- **Backup Files:** Delete all .bak* files on commit
- **Temporary Files:** Auto-cleanup on gate pass
- **Log Files:** Rotate after 7 days

### Enforcement
- Pre-commit hook: Remove .bak files
- Post-gate hook: Prune old runs
- Weekly cleanup: Remove temp files

### Storage Targets
- Repository size: < 100MB
- Run directories: ≤ 10
- Backup files: 0

## Implementation
```bash
# Prune runs (keep last 10)
ls -t .vision/runs/ | tail -n +11 | xargs rm -rf

# Remove backup files
find . -name '*.bak*' -delete
```