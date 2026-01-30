"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.activate = activate;
exports.deactivate = deactivate;
const vscode = __importStar(require("vscode"));
const path = __importStar(require("path"));
const visionRunner_1 = require("./visionRunner");
const statusBar_1 = require("./statusBar");
const lspClient_1 = require("./lspClient");
const fileWatcher_1 = require("./fileWatcher");
const dashboard_1 = require("./dashboard");
let outputChannel;
let statusBarManager;
let visionRunner;
let fileWatcher;
let dashboard;
function activate(context) {
    console.log('Vision Studio OS extension is now active');
    // Initialize output channel
    outputChannel = vscode.window.createOutputChannel('Vision Studio OS');
    context.subscriptions.push(outputChannel);
    // Initialize Vision runner
    const workspaceRoot = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
    if (!workspaceRoot) {
        vscode.window.showWarningMessage('Vision Studio OS: No workspace folder found');
        return;
    }
    // Check if .vision directory exists
    const fs = require('fs');
    const visionDir = path.join(workspaceRoot, '.vision');
    if (!fs.existsSync(visionDir)) {
        vscode.window.showWarningMessage('Vision Studio OS: .vision directory not found. Is this a Vision OS workspace?');
        return;
    }
    visionRunner = new visionRunner_1.VisionRunner(workspaceRoot, outputChannel);
    // Initialize status bar
    statusBarManager = new statusBar_1.StatusBarManager();
    context.subscriptions.push(statusBarManager.statusBarItem);
    // Activate Language Server Protocol
    (0, lspClient_1.activateLSP)(context);
    // Initialize dashboard
    dashboard = new dashboard_1.DashboardManager(context);
    // Initialize file watcher
    fileWatcher = new fileWatcher_1.FileWatcherManager(context);
    fileWatcher.startWatching(async (uri) => {
        const config = vscode.workspace.getConfiguration('vision');
        const autoNormalize = config.get('autoNormalize', true);
        if (autoNormalize) {
            await runNormalize(uri);
        }
    });
    context.subscriptions.push({ dispose: () => fileWatcher.dispose() });
    // Register commands
    context.subscriptions.push(vscode.commands.registerCommand('vision.gate', async () => {
        await runGate();
    }));
    context.subscriptions.push(vscode.commands.registerCommand('vision.normalize', async () => {
        await runNormalize();
    }));
    context.subscriptions.push(vscode.commands.registerCommand('vision.pipeline', async () => {
        await runPipeline();
    }));
    context.subscriptions.push(vscode.commands.registerCommand('vision.showDashboard', async () => {
        dashboard.show();
    }));
    // Auto-normalize on save (if enabled) - DEPRECATED: Now handled by file watcher
    // Keeping for backward compatibility
    context.subscriptions.push(vscode.workspace.onDidSaveTextDocument(async (document) => {
        // File watcher handles this now, but keep as fallback
    }));
    // Update status bar
    statusBarManager.update('Vision OS Ready', '$(check)');
    vscode.window.showInformationMessage('Vision Studio OS extension activated!');
}
async function runGate() {
    return vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: "Running Vision Gate",
        cancellable: false
    }, async (progress) => {
        outputChannel.show();
        outputChannel.appendLine('=== Running Vision Gate ===');
        outputChannel.appendLine(`Time: ${new Date().toISOString()}`);
        statusBarManager.update('Running Gate...', '$(sync~spin)');
        try {
            progress.report({ increment: 0, message: "Executing gate checks..." });
            const result = await visionRunner.runCommand('gate');
            if (result.success) {
                outputChannel.appendLine('✅ Gate passed successfully');
                statusBarManager.update('Gate: PASS', '$(pass)');
                const config = vscode.workspace.getConfiguration('vision');
                if (config.get('showNotifications', true)) {
                    vscode.window.showInformationMessage('✅ Vision Gate: All checks passed!');
                }
            }
            else {
                outputChannel.appendLine('❌ Gate failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Gate: FAIL', '$(error)');
                const action = await vscode.window.showErrorMessage('❌ Vision Gate: Failed. Check output for details.', 'Show Output');
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        }
        catch (error) {
            outputChannel.appendLine(`Error: ${error}`);
            statusBarManager.update('Gate: ERROR', '$(error)');
            vscode.window.showErrorMessage(`Vision Gate error: ${error}`);
        }
    });
}
async function runNormalize(uri) {
    const document = uri ? await vscode.workspace.openTextDocument(uri) : vscode.window.activeTextEditor?.document;
    if (!document || !document.fileName.endsWith('feature.spec.md')) {
        vscode.window.showWarningMessage('Please open a feature.spec.md file');
        return;
    }
    const featureDir = path.dirname(document.fileName);
    return vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: "Normalizing PRD",
        cancellable: false
    }, async (progress) => {
        outputChannel.show();
        outputChannel.appendLine('=== Normalizing PRD ===');
        outputChannel.appendLine(`Feature: ${path.basename(featureDir)}`);
        outputChannel.appendLine(`Time: ${new Date().toISOString()}`);
        statusBarManager.update('Normalizing...', '$(sync~spin)');
        try {
            progress.report({ increment: 0, message: "Analyzing PRD..." });
            const result = await visionRunner.runCommand('normalize', [featureDir]);
            if (result.success && result.output) {
                const report = JSON.parse(result.output);
                const health = report.health || 'UNKNOWN';
                const score = report.score || 0;
                outputChannel.appendLine(`Health: ${health} (Score: ${score})`);
                const healthIcon = health === 'GREEN' ? '$(pass)' : health === 'YELLOW' ? '$(warning)' : '$(error)';
                statusBarManager.update(`PRD: ${health}`, healthIcon);
                dashboard.updateHealth(health, score);
                const config = vscode.workspace.getConfiguration('vision');
                if (config.get('showNotifications', true)) {
                    const emoji = health === 'GREEN' ? '✅' : health === 'YELLOW' ? '⚠️' : '❌';
                    vscode.window.showInformationMessage(`${emoji} PRD Health: ${health} (${score}/100)`);
                }
            }
            else {
                outputChannel.appendLine('❌ Normalize failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Normalize: FAIL', '$(error)');
                const action = await vscode.window.showErrorMessage('❌ PRD Normalize failed. Check output for details.', 'Show Output');
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        }
        catch (error) {
            outputChannel.appendLine(`Error: ${error}`);
            statusBarManager.update('Normalize: ERROR', '$(error)');
            vscode.window.showErrorMessage(`Normalize error: ${error}`);
        }
    });
}
async function runPipeline() {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showWarningMessage('Please open a file in a feature directory');
        return;
    }
    const featureDir = path.dirname(editor.document.fileName);
    return vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: "Running Pipeline",
        cancellable: false
    }, async (progress) => {
        outputChannel.show();
        outputChannel.appendLine('=== Running Pipeline ===');
        outputChannel.appendLine(`Feature: ${path.basename(featureDir)}`);
        outputChannel.appendLine(`Time: ${new Date().toISOString()}`);
        statusBarManager.update('Running Pipeline...', '$(sync~spin)');
        try {
            progress.report({ increment: 0, message: "Generating artifacts..." });
            const result = await visionRunner.runCommand('pipeline', [featureDir]);
            if (result.success) {
                outputChannel.appendLine('✅ Pipeline completed successfully');
                statusBarManager.update('Pipeline: DONE', '$(pass)');
                const config = vscode.workspace.getConfiguration('vision');
                if (config.get('showNotifications', true)) {
                    vscode.window.showInformationMessage('✅ Pipeline completed! All artifacts generated.');
                }
            }
            else {
                outputChannel.appendLine('❌ Pipeline failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Pipeline: FAIL', '$(error)');
                const action = await vscode.window.showErrorMessage('❌ Pipeline failed. Check output for details.', 'Show Output');
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        }
        catch (error) {
            outputChannel.appendLine(`Error: ${error}`);
            statusBarManager.update('Pipeline: ERROR', '$(error)');
            vscode.window.showErrorMessage(`Pipeline error: ${error}`);
        }
    });
}
function deactivate() {
    if (outputChannel) {
        outputChannel.dispose();
    }
    return (0, lspClient_1.deactivateLSP)();
}
//# sourceMappingURL=extension.js.map