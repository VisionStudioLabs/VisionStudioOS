"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const node_1 = require("vscode-languageserver/node");
const vscode_languageserver_textdocument_1 = require("vscode-languageserver-textdocument");
const prdParser_1 = require("./prdParser");
const REQUIRED_SECTIONS = ['Title', 'Purpose', 'Requirements', 'Success Criteria'];
const connection = (0, node_1.createConnection)(node_1.ProposedFeatures.all);
const documents = new node_1.TextDocuments(vscode_languageserver_textdocument_1.TextDocument);
connection.onInitialize((params) => {
    const result = {
        capabilities: {
            textDocumentSync: node_1.TextDocumentSyncKind.Incremental,
            codeActionProvider: { codeActionKinds: [node_1.CodeActionKind.QuickFix] },
            completionProvider: { triggerCharacters: ['#', '*'] },
            hoverProvider: true
        }
    };
    return result;
});
documents.onDidChangeContent(change => {
    validatePRD(change.document);
});
connection.onCodeAction(params => {
    const document = documents.get(params.textDocument.uri);
    if (!document)
        return [];
    const actions = [];
    for (const diagnostic of params.context.diagnostics) {
        if (diagnostic.code === 'missing-section') {
            const section = diagnostic.message.replace('Missing required section: ', '');
            actions.push({
                title: `Add ${section} section`,
                kind: node_1.CodeActionKind.QuickFix,
                diagnostics: [diagnostic],
                edit: {
                    changes: {
                        [params.textDocument.uri]: [{
                                range: { start: { line: 0, character: 0 }, end: { line: 0, character: 0 } },
                                newText: `## ${section}\n\n[Add ${section} content here]\n\n`
                            }]
                    }
                }
            });
        }
    }
    return actions;
});
connection.onCompletion(params => {
    const document = documents.get(params.textDocument.uri);
    if (!document)
        return [];
    const line = document.getText({
        start: { line: params.position.line, character: 0 },
        end: params.position
    });
    const trimmed = line.trim();
    if (trimmed.startsWith('##') || trimmed.startsWith('**')) {
        return (0, prdParser_1.getAllSections)().map(section => ({
            label: section,
            kind: node_1.CompletionItemKind.Text,
            detail: (0, prdParser_1.getSectionInfo)(section),
            insertText: section,
            sortText: REQUIRED_SECTIONS.includes(section) ? '0' + section : '1' + section
        }));
    }
    return [];
});
connection.onHover(params => {
    const document = documents.get(params.textDocument.uri);
    if (!document)
        return null;
    const line = document.getText({
        start: { line: params.position.line, character: 0 },
        end: { line: params.position.line + 1, character: 0 }
    }).trim();
    if (line.startsWith('##') || (line.startsWith('**') && line.endsWith('**'))) {
        const sectionName = line.replace(/^##\s*/, '').replace(/^\*\*/, '').replace(/\*\*$/, '').trim();
        const info = (0, prdParser_1.getSectionInfo)(sectionName);
        if (info) {
            return {
                contents: {
                    kind: 'markdown',
                    value: `**${sectionName}**\n\n${info}`
                }
            };
        }
    }
    return null;
});
async function validatePRD(textDocument) {
    if (!textDocument.uri.endsWith('feature.spec.md')) {
        return;
    }
    const text = textDocument.getText();
    const diagnostics = (0, prdParser_1.parsePRD)(text);
    connection.sendDiagnostics({ uri: textDocument.uri, diagnostics });
}
documents.listen(connection);
connection.listen();
//# sourceMappingURL=server.js.map