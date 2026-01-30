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
exports.DashboardManager = void 0;
const vscode = __importStar(require("vscode"));
class DashboardManager {
    constructor(context) {
        this.context = context;
    }
    show() {
        if (this.panel) {
            this.panel.reveal();
            return;
        }
        this.panel = vscode.window.createWebviewPanel('visionDashboard', 'Vision OS Dashboard', vscode.ViewColumn.One, { enableScripts: true });
        this.panel.webview.html = this.getHtmlContent();
        this.panel.onDidDispose(() => {
            this.panel = undefined;
        });
        this.panel.webview.onDidReceiveMessage(async (message) => {
            switch (message.command) {
                case 'runGate':
                    vscode.commands.executeCommand('vision.gate');
                    break;
                case 'normalize':
                    vscode.commands.executeCommand('vision.normalize');
                    break;
                case 'runPipeline':
                    vscode.commands.executeCommand('vision.pipeline');
                    break;
            }
        });
    }
    updateHealth(health, score) {
        if (this.panel) {
            this.panel.webview.postMessage({ type: 'updateHealth', health, score });
        }
    }
    getHtmlContent() {
        return `<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Vision OS Dashboard</title>
    <style>
        body { font-family: var(--vscode-font-family); padding: 20px; background: var(--vscode-editor-background); color: var(--vscode-editor-foreground); }
        .header { margin-bottom: 30px; }
        .header h1 { margin: 0; font-size: 24px; }
        .health-card { background: var(--vscode-editor-inactiveSelectionBackground); border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        .health-score { font-size: 48px; font-weight: bold; margin: 10px 0; }
        .health-GREEN { color: #4caf50; }
        .health-YELLOW { color: #ff9800; }
        .health-RED { color: #f44336; }
        .actions { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 20px; }
        .btn { padding: 12px; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; background: var(--vscode-button-background); color: var(--vscode-button-foreground); }
        .btn:hover { background: var(--vscode-button-hoverBackground); }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }
        .stat-card { background: var(--vscode-editor-inactiveSelectionBackground); border-radius: 8px; padding: 15px; }
        .stat-label { font-size: 12px; opacity: 0.7; margin-bottom: 5px; }
        .stat-value { font-size: 24px; font-weight: bold; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 Vision OS Dashboard</h1>
        <p>Real-time PRD health and system status</p>
    </div>

    <div class="health-card">
        <div class="stat-label">PRD Health</div>
        <div id="health-score" class="health-score health-GREEN">-</div>
        <div id="health-status">Waiting for data...</div>
    </div>

    <div class="actions">
        <button class="btn" onclick="runCommand('runGate')">🛡️ Run Gate</button>
        <button class="btn" onclick="runCommand('normalize')">✅ Normalize PRD</button>
        <button class="btn" onclick="runCommand('runPipeline')">🚀 Run Pipeline</button>
    </div>

    <div class="stats">
        <div class="stat-card">
            <div class="stat-label">Extension Status</div>
            <div class="stat-value">✅ Active</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">LSP Server</div>
            <div class="stat-value">✅ Running</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">File Watcher</div>
            <div class="stat-value">✅ Enabled</div>
        </div>
    </div>

    <script>
        const vscode = acquireVsCodeApi();

        function runCommand(command) {
            vscode.postMessage({ command });
        }

        window.addEventListener('message', event => {
            const message = event.data;
            if (message.type === 'updateHealth') {
                const scoreEl = document.getElementById('health-score');
                const statusEl = document.getElementById('health-status');
                
                scoreEl.textContent = message.score + '/100';
                scoreEl.className = 'health-score health-' + message.health;
                statusEl.textContent = 'Health: ' + message.health;
            }
        });
    </script>
</body>
</html>`;
    }
}
exports.DashboardManager = DashboardManager;
//# sourceMappingURL=dashboard.js.map