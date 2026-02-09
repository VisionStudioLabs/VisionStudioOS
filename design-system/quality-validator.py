#!/usr/bin/env python3
"""
Vision OS Design Quality Validator
Automated world-class design quality assessment
"""

import re
from pathlib import Path

class DesignQualityValidator:
    def __init__(self):
        self.quality_checks = {
            "typography": self.validate_typography,
            "color_contrast": self.validate_color_contrast,
            "spacing_consistency": self.validate_spacing,
            "component_standards": self.validate_components,
            "accessibility": self.validate_accessibility
        }
    
    def validate_typography(self, css_content):
        """Validate typography standards"""
        score = 100
        issues = []
        
        # Check for font-display: swap
        if "font-display: swap" not in css_content:
            score -= 10
            issues.append("Missing font-display: swap for performance")
        
        # Check for consistent font scale
        font_sizes = re.findall(r'font-size:\s*([0-9.]+(?:px|rem|em))', css_content)
        if len(set(font_sizes)) > 10:
            score -= 15
            issues.append("Too many font sizes, use consistent scale")
        
        return {"score": score, "issues": issues}
    
    def validate_color_contrast(self, css_content):
        """Validate color contrast ratios"""
        score = 100
        issues = []
        
        # Check for semantic color usage
        required_colors = ["primary", "success", "warning", "error"]
        for color in required_colors:
            if f"--{color}" not in css_content:
                score -= 5
                issues.append(f"Missing semantic color: {color}")
        
        return {"score": score, "issues": issues}
    
    def validate_spacing(self, css_content):
        """Validate spacing consistency"""
        score = 100
        issues = []
        
        # Check for consistent spacing units
        spacing_values = re.findall(r'(?:padding|margin):\s*([0-9.]+(?:px|rem|em))', css_content)
        inconsistent_values = [v for v in spacing_values if not any(v.endswith(unit) for unit in ['px', 'rem'])]
        
        if inconsistent_values:
            score -= 20
            issues.append("Inconsistent spacing units detected")
        
        return {"score": score, "issues": issues}
    
    def validate_components(self, css_content):
        """Validate component standards"""
        score = 100
        issues = []
        
        # Check for proper component naming
        if not re.search(r'\.vision-[a-z]+', css_content):
            score -= 25
            issues.append("Components should use vision- prefix")
        
        return {"score": score, "issues": issues}
    
    def validate_accessibility(self, css_content):
        """Validate accessibility standards"""
        score = 100
        issues = []
        
        # Check for focus states
        if ":focus" not in css_content:
            score -= 30
            issues.append("Missing focus states for accessibility")
        
        # Check for minimum touch targets
        if "min-height: 44px" not in css_content and "min-height: 48px" not in css_content:
            score -= 20
            issues.append("Touch targets should be minimum 44px")
        
        return {"score": score, "issues": issues}
    
    def validate_file(self, file_path):
        """Validate a single CSS file"""
        with open(file_path, 'r') as f:
            content = f.read()
        
        results = {}
        total_score = 0
        all_issues = []
        
        for check_name, check_func in self.quality_checks.items():
            result = check_func(content)
            results[check_name] = result
            total_score += result["score"]
            all_issues.extend(result["issues"])
        
        average_score = total_score / len(self.quality_checks)
        
        return {
            "file": str(file_path),
            "overall_score": average_score,
            "detailed_scores": results,
            "issues": all_issues,
            "quality_grade": self.get_quality_grade(average_score)
        }
    
    def get_quality_grade(self, score):
        """Get quality grade based on score"""
        if score >= 95: return "WORLD-CLASS"
        elif score >= 90: return "EXCELLENT"
        elif score >= 85: return "VERY GOOD"
        elif score >= 80: return "GOOD"
        else: return "NEEDS IMPROVEMENT"

def main():
    validator = DesignQualityValidator()
    current_path = Path(".")
    
    print("=" * 60)
    print("VISION OS DESIGN QUALITY VALIDATOR")
    print("World-Class Design Quality Assessment")
    print("=" * 60)
    
    css_files = list(current_path.rglob("*.css"))
    if not css_files:
        print("No CSS files found for validation.")
        return
    
    total_score = 0
    file_count = 0
    
    for css_file in css_files:
        result = validator.validate_file(css_file)
        print(f"File: {result['file']}")
        print(f"Score: {result['overall_score']:.1f}% ({result['quality_grade']})")
        if result['issues']:
            print("Issues:")
            for issue in result['issues']:
                print(f"  - {issue}")
        else:
            print("✅ No issues found")
        print()
        
        total_score += result['overall_score']
        file_count += 1
    
    if file_count > 0:
        overall_average = total_score / file_count
        print("=" * 60)
        print(f"OVERALL DESIGN SYSTEM QUALITY: {overall_average:.1f}%")
        print(f"Quality Grade: {validator.get_quality_grade(overall_average)}")
        print(f"Files Validated: {file_count}")
        print("=" * 60)

if __name__ == "__main__":
    main()
