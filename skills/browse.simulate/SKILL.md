# browse.simulate

**Purpose:** TestClient-based browser simulation — gives Vision OS "eyes" without requiring Chromium.
Equivalent to gstack /browse but runs in-process via FastAPI TestClient.

**Inputs:** feature_dir (contains code/backend/main.py)
**Outputs:** browse-report.json, browse-snapshots/ directory

**Gate Criteria:** gate_pass=True always (reporter skill — never blocks)

**Capabilities:**
- goto(url): GET request + HTML structure extraction
- snapshot(): page structure as text (headings, links, forms, buttons)
- fill(selector, value) + click(selector): form submission simulation
- console_errors(): detect 4xx/5xx responses
- screenshot(name): save page snapshot as text artifact
- flow(steps): multi-step user journey simulation

**Used by:** test.qa-report, canary (via vision canary), design.live-review
