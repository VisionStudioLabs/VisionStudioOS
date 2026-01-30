#!/usr/bin/env python3
"""
Error Formatter - Enhanced error messages with codes and solutions
"""

import json
import sys
from pathlib import Path

ERROR_CODES = {
    "E001": {
        "title": "Missing Purpose Section",
        "solution": "Add '## Purpose' or '## 2. Purpose' section explaining why this feature exists",
        "example": "## Purpose\n\nThis feature solves [problem] for [users] because [reason]."
    },
    "E002": {
        "title": "Missing Requirements Section",
        "solution": "Add '## Requirements' section with functional and non-functional requirements",
        "example": "## Requirements\n\n1. System must validate email format\n2. Passwords must be hashed"
    },
    "E003": {
        "title": "Missing Success Criteria",
        "solution": "Add '## Success Criteria' with measurable outcomes",
        "example": "## Success Criteria\n\n- [ ] 95% of users complete signup\n- [ ] Response time < 200ms"
    },
    "E004": {
        "title": "PRD Too Short",
        "solution": "Expand PRD to at least 300 characters with detailed sections",
        "example": "Add more details to Purpose, Requirements, and Success Criteria sections"
    },
    "E010": {
        "title": "Secrets Detected",
        "solution": "Remove sensitive data (API keys, passwords, tokens) from code and docs",
        "example": "Replace: api_key='abc123' → api_key=os.getenv('API_KEY')"
    },
    "E011": {
        "title": "Format Error",
        "solution": "Fix markdown formatting issues",
        "example": "Ensure headers start with ## and have blank lines before/after"
    },
    "E020": {
        "title": "Missing Shipped Evidence",
        "solution": "Create shipped.md with completion date and evidence",
        "example": "# Shipped\n\n**Date:** 2026-01-31\n**Evidence:** All tests pass, deployed to prod"
    },
    "E021": {
        "title": "YAML Syntax Error",
        "solution": "Fix YAML syntax (check indentation, quotes, colons)",
        "example": "Use yamllint or online validator to check syntax"
    }
}

def format_error(error_code, context=""):
    """Format error with code, title, solution, and example"""
    if error_code not in ERROR_CODES:
        return f"Unknown error: {error_code}"
    
    err = ERROR_CODES[error_code]
    output = f"""
[X] {error_code}: {err['title']}

Solution:
{err['solution']}

Example:
{err['example']}
"""
    if context:
        output += f"\nContext:\n{context}\n"
    
    return output

def generate_failures_md(errors, output_path="gate.failures.md"):
    """Generate enhanced gate.failures.md"""
    content = f"""# Gate Failures - Action Required

**Generated:** {Path.cwd()}
**Status:** ❌ FAILED

---

## Quick Fixes

"""
    
    for i, (code, ctx) in enumerate(errors, 1):
        err = ERROR_CODES.get(code, {"title": "Unknown", "solution": "Check logs"})
        content += f"""
### {i}. {code}: {err['title']}

**Solution:** {err['solution']}

**Example:**
```
{err.get('example', 'N/A')}
```

---
"""
    
    content += """
## How to Fix

1. Address each issue above
2. Re-run gate: `bash .vision/scripts/vision-gate.sh`
3. Repeat until all checks pass

## Need Help?

- Check docs: `docs/error-codes.md`
- Run auto-fix: `vision fix <error-code>`
"""
    
    Path(output_path).write_text(content, encoding='utf-8')
    print(f"✅ Generated: {output_path}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python error-formatter.py <error-code> [context]")
        print("\nAvailable codes:")
        for code, info in ERROR_CODES.items():
            print(f"  {code}: {info['title']}")
        sys.exit(1)
    
    error_code = sys.argv[1]
    context = sys.argv[2] if len(sys.argv) > 2 else ""
    
    print(format_error(error_code, context))

if __name__ == "__main__":
    main()
