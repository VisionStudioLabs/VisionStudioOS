# Error Codes Reference

**Version:** 1.0  
**Last Updated:** 2026-01-31

---

## Quick Reference

| Code | Category | Title | Severity |
|------|----------|-------|----------|
| E001 | PRD | Missing Purpose | HIGH |
| E002 | PRD | Missing Requirements | HIGH |
| E003 | PRD | Missing Success Criteria | HIGH |
| E004 | PRD | PRD Too Short | MEDIUM |
| E010 | Security | Secrets Detected | CRITICAL |
| E011 | Format | Format Error | LOW |
| E020 | Shipping | Missing Shipped Evidence | HIGH |
| E021 | Config | YAML Syntax Error | MEDIUM |

---

## PRD Errors (E001-E009)

### E001: Missing Purpose Section

**Problem:** PRD doesn't explain why the feature exists

**Solution:**
```markdown
## Purpose

This feature solves [problem] for [users] because [reason].

**User:** Mobile app users
**Pain:** Cannot access accounts securely
**Why now:** Privacy regulations require auth before Q2
```

**Auto-fix:**
```bash
python .vision/scripts/error-formatter.py E001
```

---

### E002: Missing Requirements Section

**Problem:** No functional/non-functional requirements defined

**Solution:**
```markdown
## Requirements

### Functional
1. System must validate email format
2. Passwords must be hashed with bcrypt

### Non-Functional
- Performance: Login < 200ms (p95)
- Security: All passwords hashed
```

---

### E003: Missing Success Criteria

**Problem:** No measurable outcomes defined

**Solution:**
```markdown
## Success Criteria

- [ ] 95% of registration attempts succeed
- [ ] Login response time < 200ms (p95)
- [ ] Zero password leaks in security audit
- [ ] 90% user satisfaction score
```

---

### E004: PRD Too Short

**Problem:** PRD < 300 characters (too brief)

**Solution:** Expand all sections with details:
- Purpose: Why this matters
- Requirements: What system must do
- Success Criteria: How we measure success

**Target:** 500+ characters minimum

---

## Security Errors (E010-E019)

### E010: Secrets Detected

**Problem:** Sensitive data found in code/docs

**Examples:**
- API keys: `api_key = "sk_live_abc123"`
- Passwords: `password = "admin123"`
- Tokens: `token = "eyJhbGc..."`

**Solution:**
```python
# ❌ Bad
api_key = "sk_live_abc123"

# ✅ Good
api_key = os.getenv("API_KEY")
```

**Auto-fix:**
```bash
# Remove secrets from git history
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch <file>" HEAD
```

---

## Format Errors (E011-E019)

### E011: Format Error

**Problem:** Markdown formatting issues

**Common Issues:**
- Missing blank lines before/after headers
- Inconsistent header levels
- Broken links

**Solution:**
```markdown
# ✅ Good formatting

## Section Title

Content here with blank lines.

## Next Section

More content.
```

---

## Shipping Errors (E020-E029)

### E020: Missing Shipped Evidence

**Problem:** Feature marked complete but no shipped.md

**Solution:**
```markdown
# Shipped

**Date:** 2026-01-31  
**Status:** ✅ COMPLETE

## Evidence
- All tests pass (100%)
- Deployed to production
- User acceptance: 95%

## Metrics
- Performance: 7.79s (target: <20s)
- Success rate: 100%
```

---

## Config Errors (E021-E029)

### E021: YAML Syntax Error

**Problem:** Invalid YAML syntax

**Common Issues:**
- Wrong indentation (use 2 spaces)
- Missing colons
- Unquoted special characters

**Solution:**
```yaml
# ✅ Good YAML
name: my-feature
version: 1.0
settings:
  enabled: true
  timeout: 30
```

**Validation:**
```bash
# Check syntax
yamllint config.yaml

# Or use online validator
# https://www.yamllint.com/
```

---

## How to Use

### 1. Check Error Code
```bash
# Gate fails with error code
bash .vision/scripts/vision-gate.sh
# Output: ❌ E001: Missing Purpose Section
```

### 2. Get Solution
```bash
# Show detailed solution
python .vision/scripts/error-formatter.py E001
```

### 3. Fix Issue
```bash
# Apply fix manually or use auto-fix
# Edit files based on solution
```

### 4. Verify
```bash
# Re-run gate
bash .vision/scripts/vision-gate.sh
# Should pass now
```

---

## Auto-Fix Support

| Code | Auto-Fix | Command |
|------|----------|---------|
| E001 | ✅ Yes | `vision fix E001` |
| E002 | ✅ Yes | `vision fix E002` |
| E003 | ✅ Yes | `vision fix E003` |
| E004 | ❌ Manual | Expand sections |
| E010 | ⚠️ Partial | `vision fix E010` (masks secrets) |
| E011 | ✅ Yes | `vision fix E011` (format) |
| E020 | ✅ Yes | `vision fix E020` (template) |
| E021 | ❌ Manual | Fix YAML syntax |

---

## Adding New Error Codes

Edit `.vision/scripts/error-formatter.py`:

```python
ERROR_CODES = {
    "E030": {
        "title": "New Error Type",
        "solution": "How to fix it",
        "example": "Code example"
    }
}
```

---

**Need help?** Check `docs/troubleshooting.md` or run `vision help`
