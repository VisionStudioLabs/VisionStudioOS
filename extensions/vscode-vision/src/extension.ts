import * as vscode from 'vscode';
import * as path from 'path';
import { VisionRunner } from './visionRunner';
import { StatusBarManager } from './statusBar';
import { activateLSP, deactivateLSP } from './lspClient';
import { FileWatcherManager } from './fileWatcher';
import { DashboardManager } from './dashboard';

let outputChannel: vscode.OutputChannel;
let statusBarManager: StatusBarManager;
let visionRunner: VisionRunner;
let fileWatcher: FileWatcherManager;
let dashboard: DashboardManager;

export function activate(context: vscode.ExtensionContext) {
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

    visionRunner = new VisionRunner(workspaceRoot, outputChannel);

    // Initialize status bar
    statusBarManager = new StatusBarManager();
    context.subscriptions.push(statusBarManager.statusBarItem);

    // Activate Language Server Protocol
    activateLSP(context);

    // Initialize dashboard
    dashboard = new DashboardManager(context);

    // Initialize file watcher
    fileWatcher = new FileWatcherManager(context);
    fileWatcher.startWatching(async (uri) => {
        const config = vscode.workspace.getConfiguration('vision');
        const autoNormalize = config.get<boolean>('autoNormalize', true);
        if (autoNormalize) {
            await runNormalize(uri);
        }
    });
    context.subscriptions.push({ dispose: () => fileWatcher.dispose() });

    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('vision.gate', async () => {
            await runGate();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('vision.normalize', async () => {
            await runNormalize();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('vision.pipeline', async () => {
            await runPipeline();
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('vision.showDashboard', async () => {
            dashboard.show();
        })
    );

    // Auto-normalize on save (if enabled) - DEPRECATED: Now handled by file watcher
    // Keeping for backward compatibility
    context.subscriptions.push(
        vscode.workspace.onDidSaveTextDocument(async (document) => {
            // File watcher handles this now, but keep as fallback
        })
    );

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
                if (config.get<boolean>('showNotifications', true)) {
                    vscode.window.showInformationMessage('✅ Vision Gate: All checks passed!');
                }
            } else {
                outputChannel.appendLine('❌ Gate failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Gate: FAIL', '$(error)');
                
                const action = await vscode.window.showErrorMessage(
                    '❌ Vision Gate: Failed. Check output for details.',
                    'Show Output'
                );
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        } catch (error) {
            outputChannel.appendLine(`Error: ${error}`);
            statusBarManager.update('Gate: ERROR', '$(error)');
            vscode.window.showErrorMessage(`Vision Gate error: ${error}`);
        }
    });
}

async function runNormalize(uri?: vscode.Uri) {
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
                if (config.get<boolean>('showNotifications', true)) {
                    const emoji = health === 'GREEN' ? '✅' : health === 'YELLOW' ? '⚠️' : '❌';
                    vscode.window.showInformationMessage(`${emoji} PRD Health: ${health} (${score}/100)`);
                }
            } else {
                outputChannel.appendLine('❌ Normalize failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Normalize: FAIL', '$(error)');
                
                const action = await vscode.window.showErrorMessage(
                    '❌ PRD Normalize failed. Check output for details.',
                    'Show Output'
                );
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        } catch (error) {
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
                if (config.get<boolean>('showNotifications', true)) {
                    vscode.window.showInformationMessage('✅ Pipeline completed! All artifacts generated.');
                }
            } else {
                outputChannel.appendLine('❌ Pipeline failed');
                outputChannel.appendLine(result.error || 'Unknown error');
                statusBarManager.update('Pipeline: FAIL', '$(error)');
                
                const action = await vscode.window.showErrorMessage(
                    '❌ Pipeline failed. Check output for details.',
                    'Show Output'
                );
                if (action === 'Show Output') {
                    outputChannel.show();
                }
            }
        } catch (error) {
            outputChannel.appendLine(`Error: ${error}`);
            statusBarManager.update('Pipeline: ERROR', '$(error)');
            vscode.window.showErrorMessage(`Pipeline error: ${error}`);
        }
    });
}

export function deactivate() {
    if (outputChannel) {
        outputChannel.dispose();
    }
    return deactivateLSP();
}
