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
exports.StatusBarManager = void 0;
const vscode = __importStar(require("vscode"));
class StatusBarManager {
    constructor() {
        this.statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left, 100);
        this.statusBarItem.command = 'vision.showDashboard';
        this.statusBarItem.show();
    }
    update(text, icon) {
        if (icon) {
            this.statusBarItem.text = `${icon} ${text}`;
        }
        else {
            this.statusBarItem.text = text;
        }
        this.statusBarItem.show();
    }
    updateHealth(health, score) {
        let icon;
        switch (health.toUpperCase()) {
            case 'GREEN':
                icon = '$(pass)';
                break;
            case 'YELLOW':
                icon = '$(warning)';
                break;
            case 'RED':
                icon = '$(error)';
                break;
            default:
                icon = '$(question)';
        }
        this.statusBarItem.text = `${icon} PRD: ${health} (${score})`;
        this.statusBarItem.tooltip = `PRD Health: ${health}\nScore: ${score}/100\nClick for dashboard`;
        this.statusBarItem.show();
    }
    showProgress(message) {
        this.statusBarItem.text = `$(sync~spin) ${message}`;
        this.statusBarItem.show();
    }
    showSuccess(message) {
        this.statusBarItem.text = `$(check) ${message}`;
        this.statusBarItem.show();
    }
    showError(message) {
        this.statusBarItem.text = `$(error) ${message}`;
        this.statusBarItem.show();
    }
    dispose() {
        this.statusBarItem.dispose();
    }
}
exports.StatusBarManager = StatusBarManager;
//# sourceMappingURL=statusBar.js.map