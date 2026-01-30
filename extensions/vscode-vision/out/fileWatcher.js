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
exports.FileWatcherManager = void 0;
const vscode = __importStar(require("vscode"));
class FileWatcherManager {
    constructor(context) {
        this.context = context;
        this.watchers = new Map();
        this.debounceTimers = new Map();
    }
    startWatching(callback) {
        this.onChangeCallback = callback;
        const config = vscode.workspace.getConfiguration('vision');
        const enabled = config.get('watcher.enabled', true);
        if (!enabled) {
            return;
        }
        const pattern = '**/feature.spec.md';
        const watcher = vscode.workspace.createFileSystemWatcher(pattern);
        watcher.onDidChange(uri => this.handleChange(uri));
        watcher.onDidCreate(uri => this.handleChange(uri));
        this.context.subscriptions.push(watcher);
        this.watchers.set(pattern, watcher);
    }
    handleChange(uri) {
        const config = vscode.workspace.getConfiguration('vision');
        const debounceMs = config.get('watcher.debounceMs', 1000);
        const key = uri.toString();
        if (this.debounceTimers.has(key)) {
            clearTimeout(this.debounceTimers.get(key));
        }
        const timer = setTimeout(async () => {
            this.debounceTimers.delete(key);
            if (this.onChangeCallback) {
                await this.onChangeCallback(uri);
            }
        }, debounceMs);
        this.debounceTimers.set(key, timer);
    }
    dispose() {
        this.debounceTimers.forEach(timer => clearTimeout(timer));
        this.debounceTimers.clear();
        this.watchers.forEach(watcher => watcher.dispose());
        this.watchers.clear();
    }
}
exports.FileWatcherManager = FileWatcherManager;
//# sourceMappingURL=fileWatcher.js.map