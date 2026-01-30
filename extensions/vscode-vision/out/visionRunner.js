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
exports.VisionRunner = void 0;
const vscode = __importStar(require("vscode"));
const path = __importStar(require("path"));
const child_process_1 = require("child_process");
const util_1 = require("util");
const execAsync = (0, util_1.promisify)(child_process_1.exec);
class VisionRunner {
    constructor(workspaceRoot, outputChannel) {
        this.workspaceRoot = workspaceRoot;
        this.outputChannel = outputChannel;
        const config = vscode.workspace.getConfiguration('vision');
        const configPath = config.get('binaryPath', '.vision/bin/vision');
        this.binaryPath = path.join(workspaceRoot, configPath);
    }
    async runCommand(command, args = []) {
        try {
            // Build command
            const isWindows = process.platform === 'win32';
            const shell = isWindows ? 'cmd.exe' : '/bin/bash';
            const cmdPrefix = isWindows ? '' : 'bash ';
            let fullCommand;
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
            let output;
            if (command === 'normalize') {
                // Try to read feature.prd.report.json
                const reportPath = path.join(args[0], 'feature.prd.report.json');
                try {
                    const fs = require('fs');
                    if (fs.existsSync(reportPath)) {
                        output = fs.readFileSync(reportPath, 'utf8');
                    }
                }
                catch (e) {
                    this.outputChannel.appendLine(`Warning: Could not read report: ${e}`);
                }
            }
            return {
                success: true,
                output: output || stdout
            };
        }
        catch (error) {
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
    getBinaryPath() {
        return this.binaryPath;
    }
    getWorkspaceRoot() {
        return this.workspaceRoot;
    }
}
exports.VisionRunner = VisionRunner;
//# sourceMappingURL=visionRunner.js.map