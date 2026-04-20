#!/usr/bin/env python3
"""
PRD Normalize Script — Zero-to-One World-Class Standard v4
Real Content-Quality Scoring: depth, completeness, specificity

Scoring per section (max 100pt total):
  Each section scored 0-6pt:
    +1  header exists
    +1  sufficient depth (length >= min_len chars)
    +2  specificity: measurable metrics OR rich structural keywords (>= threshold)
    +2  completeness: all required sub-elements present (>= required_kw_count)
  16 sections x 6pt = 96pt
  Bonus +4pt: all 16 sections score 6/6
  Total max = 100pt

GREEN >= 80 | YELLOW 60-79 | RED < 60
Pipeline BLOCKS if any CORE section scores 0 (missing header)
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


# SECTIONS schema per entry:
#   tier, aliases, specificity_keywords, required_keywords, min_len, required_kw_count
#
# specificity_keywords: checked for has_metrics (structural richness for keyword_only sections)
# required_keywords:    ALL of these must appear for full completeness score
# min_len:              minimum chars for depth (+1)
# required_kw_count:    how many required_keywords must match for +2 completeness
SECTIONS = {
    # CORE — pipeline blocks if missing
    "title": (
        "CORE", ["title"],
        ["world-class", "platform", "system", "management", "service", "engine", "solution"],
        ["world-class", "platform", "system"],
        60, 2,
    ),
    "purpose": (
        "CORE", ["purpose"],
        None,  # uses numeric metrics
        ["business value", "market", "target"],
        120, 3,
    ),
    "requirements": (
        "CORE", ["requirements", "requirement"],
        None,
        ["p0", "must have", "[ ]", "p1", "should have"],
        300, 4,
    ),
    "success criteria": (
        "CORE", ["success criteria", "success"],
        None,
        ["%", "ms", "uptime", "coverage"],
        150, 4,
    ),
    "api contract": (
        "CORE", ["api contract", "api_contract", "endpoints", "api"],
        ["post", "get", "put", "delete", "/health", "/metrics", "jwt", "auth", "bearer", "error"],
        ["post", "get", "delete", "/health", "/metrics", "jwt"],
        400, 5,
    ),
    "data model": (
        "CORE", ["data model", "data_model", "schema", "entities"],
        ["id", "uuid", "created_at", "fk", "relationship", "index", "user", "table", "soft delete"],
        ["uuid", "created_at", "fk", "relationship"],
        200, 4,
    ),
    # STANDARD
    "goals": (
        "STANDARD", ["goals", "goal", "objective"],
        None,
        ["%", "ms", "kpi", "primary", "secondary"],
        100, 4,
    ),
    "tech stack": (
        "STANDARD", ["tech stack", "tech_stack", "technology", "stack"],
        ["fastapi", "postgresql", "docker", "prometheus", "react", "python", "kubernetes", "github actions"],
        ["fastapi", "postgresql", "docker", "prometheus"],
        200, 4,
    ),
    "observability": (
        "STANDARD", ["observability", "monitoring", "metrics"],
        None,
        ["/metrics", "prometheus", "alert", "grafana", "p95", "logging"],
        150, 5,
    ),
    "risks": (
        "STANDARD", ["risks", "risk", "mitigation"],
        None,
        ["mitigation", "probability", "impact", "low", "medium", "high"],
        150, 5,
    ),
    "security": (
        "STANDARD", ["security", "compliance", "authentication"],
        None,
        ["jwt", "cors", "rate limit", "owasp", "encryption", "tls"],
        150, 5,
    ),
    "system architecture": (
        "STANDARD", ["system architecture", "architecture"],
        ["api", "layer", "component", "database", "service", "client", "fastapi", "observability", "payment"],
        ["api", "layer", "database", "observability"],
        150, 4,
    ),
    # ADVANCED
    "problem statement": (
        "ADVANCED", ["problem statement", "problem"],
        None,
        ["pain", "market size", "$", "current"],
        150, 4,
    ),
    "competitive": (
        "ADVANCED", ["competitive", "competition", "market", "competitor"],
        ["competitor", "advantage", "vs", "strength", "weakness", "open source", "faster"],
        ["competitor", "advantage", "strength", "weakness"],
        150, 4,
    ),
    "user stories": (
        "ADVANCED", ["user stories", "user_stories"],
        None,
        ["as a", "i want to", "so that", "acceptance"],
        200, 4,
    ),
    "business value": (
        "ADVANCED", ["business value", "business_value", "roi", "revenue"],
        None,
        ["roi", "revenue", "year", "$", "break-even"],
        150, 5,
    ),
}

CORE     = [k for k, v in SECTIONS.items() if v[0] == "CORE"]
STANDARD = [k for k, v in SECTIONS.items() if v[0] == "STANDARD"]
ADVANCED = [k for k, v in SECTIONS.items() if v[0] == "ADVANCED"]
ALL      = CORE + STANDARD + ADVANCED  # 16 sections


def _extract_section_content(content: str, header_aliases: list) -> str:
    """Extract text under a matched header until the next header of same or higher level."""
    lines = content.splitlines()
    hpat = re.compile(r'^(#{1,3})\s*(?:\d+[.)]\s*)?(.+?)(?:\s*\[.*\])?$', re.IGNORECASE)

    in_section = False
    section_level = 2
    section_lines = []

    for line in lines:
        m = hpat.match(line)
        if m:
            level = len(m.group(1))
            text  = m.group(2).strip().lower()
            is_target = any(alias in text for alias in header_aliases)

            if is_target and not in_section:
                in_section = True
                section_level = level
                continue
            elif in_section and level <= section_level:
                # same or higher level header — end of section
                break
        if in_section:
            section_lines.append(line)

    return '\n'.join(section_lines).strip()


def _score_section(sec_name: str, content: str) -> tuple:
    """Returns (score 0-6, detail dict)."""
    _, aliases, specificity_kws, required_kws, min_len, required_kw_count = SECTIONS[sec_name]

    # +1: header exists
    hpat = re.compile(r'^#{1,3}\s*(?:\d+[.)]\s*)?(.+?)$', re.IGNORECASE)
    header_exists = any(
        any(alias in m.group(1).strip().lower() for alias in aliases)
        for line in content.splitlines()
        if (m := hpat.match(line))
    )
    if not header_exists:
        return 0, {"header": False, "length": 0, "has_metrics": False, "has_keywords": False}

    sec_content = _extract_section_content(content, aliases)
    content_lower = sec_content.lower()
    score = 1  # header exists

    # +1: sufficient depth
    length = len(sec_content)
    if length >= min_len:
        score += 1

    # +2: specificity — numeric metrics OR structural keyword richness
    if specificity_kws is not None:
        # structural sections: count keyword matches (need >= half of specificity_kws)
        kw_hits = sum(1 for kw in specificity_kws if kw in content_lower)
        has_metrics = kw_hits >= max(2, len(specificity_kws) // 2)
    else:
        # content sections: require actual measurable numbers
        has_metrics = bool(re.search(
            r'\d+\s*(%|ms|s\b|rps|rpm|\$|k\b|m\b|b\b|x\b|min\b|h\b|hr\b|req|t\b)',
            content_lower
        )) or bool(re.search(r'\d{2,}', sec_content))
    if has_metrics:
        score += 2

    # +2: completeness — required sub-elements all present
    kw_matches = sum(1 for kw in required_kws if kw in content_lower)
    has_keywords = kw_matches >= required_kw_count
    if has_keywords:
        score += 2

    return min(score, 6), {
        "header": True, "length": length,
        "has_metrics": has_metrics, "has_keywords": has_keywords,
        "kw_matches": kw_matches, "kw_required": required_kw_count,
    }


class PRDNormalizer:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.prd_file    = self.feature_dir / "feature.spec.md"
        self.report_file = self.feature_dir / "feature.prd.report.json"
        # gstack /learn: load prior learnings for this domain
        self._prior = self._load_prior()

    def _load_prior(self) -> dict:
        """Load domain-specific patterns from knowledge.json."""
        root = Path(__file__).parent.parent.parent.parent
        kf = root / ".vision" / "learn" / "knowledge.json"
        if not kf.exists():
            return {}
        try:
            data = json.loads(kf.read_text(encoding='utf-8', errors='replace'))
        except Exception:
            return {}
        # Detect domain from feature dir name
        name = self.feature_dir.name.lower()
        domain = 'general'
        for d, keys in [('payment', ['payment', 'pay', 'fin']),
                        ('gaming', ['game', 'gaming']),
                        ('ecommerce', ['ecom', 'shop']),
                        ('social_media', ['social', 'sns']),
                        ('video_streaming', ['video', 'stream']),
                        ('iot', ['iot', 'device']),
                        ('supply_chain', ['supply', 'scm']),
                        ('smart_city', ['city', 'smart'])]:
            if any(k in name for k in keys):
                domain = d
                break
        pat = data.get('patterns', {}).get(domain, {})
        return {
            'domain': domain,
            'known_issues': pat.get('known_issues', []) if isinstance(pat, dict) else [],
        }

    def normalize(self):
        if not self.prd_file.exists():
            return self._error("PRD file not found")

        content = self.prd_file.read_text(encoding='utf-8', errors='replace')
        section_scores  = {}
        section_details = {}
        for sec in ALL:
            s, d = _score_section(sec, content)
            section_scores[sec]  = s
            section_details[sec] = d

        raw   = sum(section_scores.values())
        bonus = 4 if all(section_scores[k] == 6 for k in ALL) else 0
        score = min(raw + bonus, 100)
        health = "GREEN" if score >= 80 else "YELLOW" if score >= 60 else "RED"

        report = {
            "timestamp":      datetime.now().isoformat(),
            "health":         health,
            "score":          score,
            "sections_found": sum(1 for s in section_scores.values() if s > 0),
            "sections_total": len(ALL),
            "section_scores": section_scores,
            "warnings":       self._warnings(section_scores, section_details, content),
        }
        self.report_file.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8'
        )
        return report

    def _warnings(self, scores, details, content):
        w = []
        for sec in CORE:
            s = scores[sec]
            d = details[sec]
            if s == 0:
                w.append(f"[CORE-MISSING] '{sec}' — pipeline will BLOCK")
            elif s < 6:
                if not d.get("has_metrics"):
                    w.append(f"[CORE-WEAK] '{sec}' — insufficient specificity/metrics")
                if not d.get("has_keywords"):
                    req = d.get('kw_required', '?')
                    got = d.get('kw_matches', 0)
                    w.append(f"[CORE-WEAK] '{sec}' — completeness {got}/{req} required keywords")
                if d.get("length", 0) < SECTIONS[sec][4]:
                    w.append(f"[CORE-WEAK] '{sec}' — too short ({d['length']} < {SECTIONS[sec][4]} chars)")
        for sec in STANDARD:
            s = scores[sec]
            d = details[sec]
            if s == 0:
                w.append(f"[STANDARD-MISSING] '{sec}'")
            elif s < 4:
                w.append(f"[STANDARD-WEAK] '{sec}' — needs more depth/completeness")
        for sec in ADVANCED:
            if scores[sec] == 0:
                w.append(f"[ADVANCED-MISSING] '{sec}'")
        if len(content) < 2000:
            w.append("[LENGTH] PRD too short (<2000 chars) for world-class standard")
        return w

    def _error(self, msg):
        return {"timestamp": datetime.now().isoformat(), "health": "ERROR", "score": 0, "error": msg}


# Forcing questions (gstack /office-hours style) — shown when CORE sections are missing
_FORCING_QUESTIONS = [
    "Name one specific human who desperately needs this. Not a persona -- a real person.",
    "What do they do today without this? Why is that painful enough to change?",
    "What is the narrowest wedge -- the one thing that must work perfectly on day one?",
    "What would make someone say 'whoa' when they first see this?",
    "What assumption in this request is most likely wrong?",
    "In 5 years, what does the world look like if this succeeds?",
]


def _print_forcing_questions(missing_core: list) -> None:
    """Print YC-style forcing questions when CORE sections are absent."""
    print("")
    print("  +" + "=" * 62 + "+")
    print("  |  OFFICE HOURS: Answer these before writing code            |")
    print("  +" + "=" * 62 + "+")
    print(f"  | Missing CORE sections: {', '.join(missing_core):<38}|")
    print("  +" + "-" * 62 + "+")
    for i, q in enumerate(_FORCING_QUESTIONS, 1):
        # wrap at 60 chars
        words, line, lines = q.split(), "", []
        for w in words:
            if len(line) + len(w) + 1 > 58:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        if line:
            lines.append(line)
        print(f"  | Q{i}: {lines[0]:<58}|")
        for extra in lines[1:]:
            print(f"  |     {extra:<58}|")
    print("  +" + "=" * 62 + "+")
    print("  Update feature.spec.md with answers, then re-run normalize.")
    print("")


def main():
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    feature_dir = sys.argv[1] if len(sys.argv) > 1 else '.'
    if not os.path.exists(feature_dir):
        print(f"Error: Directory not found: {feature_dir}")
        sys.exit(1)

    result = PRDNormalizer(feature_dir).normalize()
    score  = result.get('score', 0)
    health = result.get('health', 'ERROR')
    found  = result.get('sections_found', 0)
    total  = result.get('sections_total', 16)

    print(f"Health: {health} | Score: {score}/100 | Sections: {found}/{total}")

    # gstack /learn: Prior learning applied -- show domain patterns before warnings
    normalizer = PRDNormalizer(feature_dir)
    prior = normalizer._prior
    if prior.get('known_issues'):
        print(f"  [PRIOR LEARNING] Domain: {prior['domain']} -- {len(prior['known_issues'])} known issues from history")
        for issue in prior['known_issues'][:2]:
            print(f"    - {issue[:80]}")

    # 6.1.85: Tier breakdown with subtotals and improvement priority
    section_scores_data = result.get('section_scores', {})
    tiers = [('CORE', CORE), ('STD', STANDARD), ('ADV', ADVANCED)]
    print(f"")
    print(f"  {'Tier':<5} {'Section':<22} {'Score':<8} {'Bar':<10} Status")
    print(f"  {'-'*5} {'-'*22} {'-'*8} {'-'*10} {'-'*10}")
    for tier_label, tier_secs in tiers:
        tier_total = sum(section_scores_data.get(s, 0) for s in tier_secs)
        tier_max = len(tier_secs) * 6
        for sec in tier_secs:
            s = section_scores_data.get(sec, 0)
            bar = '#' * s + '.' * (6 - s)
            flag = 'OK' if s >= 4 else ('!' if s > 0 else 'MISSING')
            print(f"  [{tier_label}] {sec:<22} {s}/6     {bar:<10} {flag}")
        pct = round(tier_total / tier_max * 100) if tier_max else 0
        print(f"  {'':5} {'Subtotal':<22} {tier_total}/{tier_max}  {'':10} {pct}%")
        print(f"  {'-'*60}")

    # Improvement priority: lowest-scoring CORE sections first
    low_core = sorted(
        [(sec, section_scores_data.get(sec, 0)) for sec in CORE if section_scores_data.get(sec, 0) < 6],
        key=lambda x: x[1]
    )
    if low_core:
        print(f"  [PRIORITY] Improve these CORE sections for biggest score gain:")
        for sec, s in low_core[:3]:
            gain = 6 - s
            print(f"    +{gain}pt  {sec} (currently {s}/6)")

    for w in result.get('warnings', []):
        print(f"  [WARN] {w}")

    # Show forcing questions when CORE sections are missing
    missing_core = [
        sec for sec in CORE
        if result.get('section_scores', {}).get(sec, 0) == 0
    ]
    if missing_core:
        _print_forcing_questions(missing_core)

    return 0 if health != 'ERROR' else 1


if __name__ == "__main__":
    sys.exit(main())
