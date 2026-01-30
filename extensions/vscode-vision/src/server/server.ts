import {
    createConnection,
    TextDocuments,
    ProposedFeatures,
    InitializeParams,
    TextDocumentSyncKind,
    InitializeResult,
    CodeActionKind,
    CompletionItem,
    CompletionItemKind,
    Hover
} from 'vscode-languageserver/node';
import { TextDocument } from 'vscode-languageserver-textdocument';
import { parsePRD, getSectionInfo, getAllSections } from './prdParser';

const REQUIRED_SECTIONS = ['Title', 'Purpose', 'Requirements', 'Success Criteria'];
const connection = createConnection(ProposedFeatures.all);
const documents: TextDocuments<TextDocument> = new TextDocuments(TextDocument);

connection.onInitialize((params: InitializeParams) => {
    const result: InitializeResult = {
        capabilities: {
            textDocumentSync: TextDocumentSyncKind.Incremental,
            codeActionProvider: { codeActionKinds: [CodeActionKind.QuickFix] },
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
    if (!document) return [];

    const actions = [];
    for (const diagnostic of params.context.diagnostics) {
        if (diagnostic.code === 'missing-section') {
            const section = diagnostic.message.replace('Missing required section: ', '');
            actions.push({
                title: `Add ${section} section`,
                kind: CodeActionKind.QuickFix,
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
    if (!document) return [];

    const line = document.getText({
        start: { line: params.position.line, character: 0 },
        end: params.position
    });

    const trimmed = line.trim();
    if (trimmed.startsWith('##') || trimmed.startsWith('**')) {
        return getAllSections().map(section => ({
            label: section,
            kind: CompletionItemKind.Text,
            detail: getSectionInfo(section),
            insertText: section,
            sortText: REQUIRED_SECTIONS.includes(section) ? '0' + section : '1' + section
        }));
    }
    return [];
});

connection.onHover(params => {
    const document = documents.get(params.textDocument.uri);
    if (!document) return null;

    const line = document.getText({
        start: { line: params.position.line, character: 0 },
        end: { line: params.position.line + 1, character: 0 }
    }).trim();

    if (line.startsWith('##') || (line.startsWith('**') && line.endsWith('**'))) {
        const sectionName = line.replace(/^##\s*/, '').replace(/^\*\*/, '').replace(/\*\*$/, '').trim();
        const info = getSectionInfo(sectionName);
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

async function validatePRD(textDocument: TextDocument): Promise<void> {
    if (!textDocument.uri.endsWith('feature.spec.md')) {
        return;
    }

    const text = textDocument.getText();
    const diagnostics = parsePRD(text);
    
    connection.sendDiagnostics({ uri: textDocument.uri, diagnostics });
}

documents.listen(connection);
connection.listen();
