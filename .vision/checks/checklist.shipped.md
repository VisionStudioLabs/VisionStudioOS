# Shipped Checklist (Feature Release)

> This checklist is for changing `feature.spec.md` status to `shipped`.

## 1) PRD Quality (Hard requirement)
- [ ] Run PRD normalize:
      `vision run-skill skill.prd.normalize <feature_dir>`
- [ ] Confirm `feature.prd.report.json` exists
- [ ] Confirm `prd.health.level` is **green**
- [ ] Confirm `prd.health.score` is acceptable (team baseline: >= 95 recommended)

## 2) Fixups Discipline
- [ ] If PRD was yellow/red earlier, `feature.fixups.md` exists and reflects work done
- [ ] Fixups list is not being regenerated after manual checks (avoid losing `- [x]`)

## 3) Gate Pass
- [ ] Run:
      `VISION_FEATURE_DIR=<feature_dir> vision gate`
- [ ] Gate is PASS with exit code 0

## 4) Evidence / Traceability
- [ ] Link to PR/commit that set status to `shipped`
- [ ] Record shipped date and owner in Feature Meta
- [ ] Optional: paste PRD report summary (score/level/warnings count)

## 5) Post-Ship (Optional but recommended)
- [ ] Create a follow-up issue for remaining fixups (if any)
- [ ] Update runbook / release notes if required
