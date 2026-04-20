#!/usr/bin/env python3
"""
Design Quality Analyzer — static analysis of design tokens and CSS.
Falls back gracefully when axe/lighthouse are unavailable.
"""

import json
import re
import sys
from pathlib import Path


class RealDesignAnalyzer:
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.results = {}

    def check_accessibility(self):
        """Check WCAG compliance from design tokens (static analysis)."""
        # Check design-quality-report.json from design.validator skill
        report = self.feature_dir / 'design-quality-report.json'
        if report.exists():
            try:
                data = json.loads(report.read_text(encoding='utf-8', errors='replace'))
                contrast = data.get('contrast', {}).get('min_ratio', 0)
                # WCAG AA requires 4.5:1 for normal text
                if contrast >= 7.0:
                    return 10
                elif contrast >= 4.5:
                    return 8
                elif contrast >= 3.0:
                    return 5
                return 3
            except Exception:
                pass
        # Check CSS for accessibility patterns
        css_files = list(self.feature_dir.rglob('*.css'))
        score = 5
        for css_file in css_files:
            try:
                content = css_file.read_text(encoding='utf-8', errors='ignore')
                if 'prefers-reduced-motion' in content:
                    score += 2
                if ':focus' in content:
                    score += 2
                if 'aria' in content.lower():
                    score += 1
            except Exception:
                pass
        return min(10, score)

    def check_performance(self):
        """Check performance budget from design tokens."""
        report = self.feature_dir / 'design-ultimate' / 'ultimate-design-report.json'
        if report.exists():
            try:
                data = json.loads(report.read_text(encoding='utf-8', errors='replace'))
                score = data.get('final_score', 0)
                return min(10, round(score / 10, 1))
            except Exception:
                pass
        # Check CSS size as proxy
        css_files = list(self.feature_dir.rglob('*.css'))
        if not css_files:
            return 5
        total_kb = sum(f.stat().st_size for f in css_files) / 1024
        if total_kb < 50:
            return 10
        elif total_kb < 100:
            return 8
        return 5

    def check_design_tokens(self):
        """Check design tokens completeness."""
        tokens_file = self.feature_dir / 'design.tokens.md'
        if not tokens_file.exists():
            # Check design-ultimate directory
            tokens_json = self.feature_dir / 'design-ultimate' / 'design-tokens-ultimate.json'
            if not tokens_json.exists():
                return 0
            try:
                data = json.loads(tokens_json.read_text(encoding='utf-8', errors='replace'))
                score = 0
                if 'colors' in data:
                    score += 3
                if 'typography' in data:
                    score += 2
                if 'spacing' in data:
                    score += 2
                if 'goldenRatio' in data or 'pixelPerfect' in data:
                    score += 2
                if 'darkMode' in data:
                    score += 1
                return min(10, score)
            except Exception:
                return 3

        content = tokens_file.read_text(encoding='utf-8', errors='ignore')
        score = 0
        for keyword, pts in [('color', 2), ('typography', 2), ('spacing', 2),
                              ('component', 2), ('golden', 1), ('dark', 1)]:
            if keyword in content.lower():
                score += pts
        return min(10, score)

    def check_responsive(self):
        """Check responsive design patterns."""
        css_files = list(self.feature_dir.rglob('*.css'))
        if not css_files:
            return 5
        score = 0
        for css_file in css_files:
            try:
                content = css_file.read_text(encoding='utf-8', errors='ignore')
                if '@media' in content:
                    score += 3
                if 'mobile' in content.lower() or 'sm:' in content:
                    score += 2
                if 'flex' in content or 'grid' in content:
                    score += 2
                if 'max-width' in content:
                    score += 2
                if 'viewport' in content:
                    score += 1
            except Exception:
                pass
        return min(10, score)

    def analyze(self):
        """Run all design checks."""
        print(f"\n[REAL DESIGN] {self.feature_dir.name}")
        scores = {
            'accessibility': self.check_accessibility(),
            'performance':   self.check_performance(),
            'tokens':        self.check_design_tokens(),
            'responsive':    self.check_responsive(),
        }
        for check, score in scores.items():
            status = "[OK]" if score >= 7 else "[--]"
            print(f"  {status} {check}: {score:.1f}/10")
        total = sum(scores.values()) / len(scores)
        final_score = round(total * 10, 1)
        self.results = {'scores': scores, 'total': final_score}
        print(f"  [TOTAL] {final_score}/100")
        return final_score


def main():
    if len(sys.argv) < 2:
        print("Usage: python design-analyzer.py <feature_dir>")
        sys.exit(1)
    analyzer = RealDesignAnalyzer(sys.argv[1])
    score = analyzer.analyze()
    print(f"\n[FINAL] {score}/100")
    return 0 if score >= 80 else 1


if __name__ == "__main__":
    sys.exit(main())
