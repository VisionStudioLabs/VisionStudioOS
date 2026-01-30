import * as vscode from 'vscode';
import * as path from 'path';
import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

export interface CommandResult {
    success: boolean;
    output?: string;
    error?: string;
}

export class VisionRunner {
    private workspaceRoot: string;
    private outputChannel: vscode.OutputChannel;
    private binaryPath: string;

    constructor(workspaceRoot: string, outputChannel: vscode.OutputChannel) {
        this.workspaceRoot = workspaceRoot;
        this.outputChannel = outputChannel;
        
        const config = vscode.workspace.getConfiguration('vision');
        const configPath = config.get<string>('binaryPath', '.vision/bin/vision');
        this.binaryPath = path.join(workspaceRoot, configPath);
    }

    async runCommand(command: string, args: string[] = []): Promise<CommandResult> {
        try {
            // Build command
            const isWindows = process.platform === 'win32';
            const shell = isWindows ? 'cmd.exe' : '/bin/bash';
            const cmdPrefix = isWindows ? '' : 'bash ';
            
            let fullCommand: string;
            
            switch (command) {
                case 'gate':
                    fullCommand = isWindows 
                        ? `bash .vision\\scripts\\vision-gate.sh`
                        : `bash .vision/scripts/vision-gate.sh`;
                    break;
                    
                case 'normalize':
                    if (args.length === 0) {
                        throw new Error('Feature directory required for normalize');
                    }
                    fullCommand = `${cmdPrefix}${this.binaryPath} run-skill prd.normalize ${args[0]}`;
                    break;
                    
                case 'pipeline':
                    if (args.length === 0) {
                        throw new Error('Feature directory required for pipeline');
                    }
                    const pipelineScript = isWindows
                        ? `.vision\\scripts\\pipeline-e2e.ps1`
                        : `.vision/scripts/pipeline-e2e.sh`;
                    fullCommand = isWindows
                        ? `pwsh ${pipelineScript} ${args[0]}`
                        : `bash ${pipelineScript} ${args[0]}`;
                    break;
                    
                default:
                    throw new Error(`Unknown command: ${command}`);
            }

            this.outputChannel.appendLine(`Executing: ${fullCommand}`);
            this.outputChannel.appendLine(`Working directory: ${this.workspaceRoot}`);

            // Execute command
            const { stdout, stderr } = await execAsync(fullCommand, {
                cwd: this.workspaceRoot,
                shell: shell,
                maxBuffer: 10 * 1024 * 1024, // 10MB buffer
                timeout: 300000 // 5 minutes timeout
            });

            // Log output
            if (stdout) {
                this.outputChannel.appendLine('--- Output ---');
                this.outputChannel.appendLine(stdout);
            }
            
            if (stderr) {
                this.outputChannel.appendLine('--- Stderr ---');
                this.outputChannel.appendLine(stderr);
            }

            // Parse result
            let output: string | undefined;
            
            if (command === 'normalize') {
                // Try to read feature.prd.report.json
                const reportPath = path.join(args[0], 'feature.prd.report.json');
                try {
                    const fs = require('fs');
                    if (fs.existsSync(reportPath)) {
                        output = fs.readFileSync(reportPath, 'utf8');
                    }
                } catch (e) {
                    this.outputChannel.appendLine(`Warning: Could not read report: ${e}`);
                }
            }

            return {
                success: true,
                output: output || stdout
            };

        } catch (error: any) {
            this.outputChannel.appendLine('--- Error ---');
            this.outputChannel.appendLine(error.message || String(error));
            
            if (error.stdout) {
                this.outputChannel.appendLine('--- Stdout ---');
                this.outputChannel.appendLine(error.stdout);
            }
            
            if (error.stderr) {
                this.outputChannel.appendLine('--- Stderr ---');
                this.outputChannel.appendLine(error.stderr);
            }

            return {
                success: false,
                error: error.message || String(error)
            };
        }
    }

    getBinaryPath(): string {
        return this.binaryPath;
    }

    getWorkspaceRoot(): string {
        return this.workspaceRoot;
    }
}
