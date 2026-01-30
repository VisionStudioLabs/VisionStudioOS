"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.parsePRD = parsePRD;
exports.getSectionInfo = getSectionInfo;
exports.getAllSections = getAllSections;
const node_1 = require("vscode-languageserver/node");
const REQUIRED_SECTIONS = ['Title', 'Purpose', 'Requirements', 'Success Criteria'];
const OPTIONAL_SECTIONS = ['Constraints', 'Dependencies', 'Timeline', 'Risks'];
function parsePRD(text) {
    const diagnostics = [];
    const lines = text.split('\n');
    const foundSections = new Map();
    const duplicates = new Set();
    // Performance: Single pass through document
    lines.forEach((line, index) => {
        const trimmed = line.trim();
        // Section detection
        if (trimmed.startsWith('##') || (trimmed.startsWith('**') && trimmed.endsWith('**'))) {
            const sectionName = trimmed.replace(/^##\s*/, '').replace(/^\*\*/, '').replace(/\*\*$/, '').trim();
            if (foundSections.has(sectionName)) {
                duplicates.add(sectionName);
                diagnostics.push({
                    severity: node_1.DiagnosticSeverity.Warning,
                    range: { start: { line: index, character: 0 }, end: { line: index, character: line.length } },
                    message: `Duplicate section: ${sectionName}`,
                    source: 'vision-prd',
                    code: 'duplicate-section'
                });
            }
            foundSections.set(sectionName, index);
        }
        // Line length check (only for content lines)
        if (trimmed.length > 200 && !trimmed.startsWith('#') && !trimmed.startsWith('**')) {
            diagnostics.push({
                severity: node_1.DiagnosticSeverity.Information,
                range: { start: { line: index, character: 0 }, end: { line: index, character: line.length } },
                message: 'Line too long (>200 chars). Consider breaking into multiple lines.',
                source: 'vision-prd'
            });
        }
    });
    // Check missing sections
    REQUIRED_SECTIONS.forEach(section => {
        if (!foundSections.has(section)) {
            diagnostics.push({
                severity: node_1.DiagnosticSeverity.Error,
                range: { start: { line: 0, character: 0 }, end: { line: 0, character: 0 } },
                message: `Missing required section: ${section}`,
                source: 'vision-prd',
                code: 'missing-section'
            });
        }
    });
    return diagnostics;
}
function getSectionInfo(sectionName) {
    const info = {
        'Title': 'Feature name and brief description',
        'Purpose': 'Why this feature exists and what problem it solves',
        'Requirements': 'Functional and non-functional requirements',
        'Success Criteria': 'Measurable criteria to determine feature success',
        'Constraints': 'Technical, business, or resource limitations',
        'Dependencies': 'External systems, APIs, or features required',
        'Timeline': 'Estimated development and delivery schedule',
        'Risks': 'Potential risks and mitigation strategies'
    };
    return info[sectionName];
}
function getAllSections() {
    return [...REQUIRED_SECTIONS, ...OPTIONAL_SECTIONS];
}
//# sourceMappingURL=prdParser.js.map