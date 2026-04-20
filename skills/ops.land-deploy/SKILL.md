# ops.land-deploy

**Purpose:** Merge PR → wait for CI → deploy → verify production health.
gstack /land-and-deploy equivalent. One command from "approved" to "verified in production."

**Inputs:** feature_dir (contains deploy config), optional --pr-url, --platform
**Outputs:** land-deploy-report.json

**Gate Criteria:** gate_pass = health check passes after deploy

**Flow:**
1. Read deploy config from feature_dir/.deploy-config.json or vision.config.yaml
2. Merge PR (git merge or GitHub API)
3. Poll CI status (GitHub Actions API or local test run)
4. Execute deploy command (platform-specific)
5. Poll health endpoint (max 5 min, 10s intervals)
6. Run canary checks (browse.simulate)
7. Report: deployed version, health status, rollback command if failed

**Platforms:** docker-compose, fly.io, render, vercel, netlify, github-actions, custom
