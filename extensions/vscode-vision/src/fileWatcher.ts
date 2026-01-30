import * as vscode from 'vscode';
import * as path from 'path';

export class FileWatcherManager {
    private watchers: Map<string, vscode.FileSystemWatcher> = new Map();
    private debounceTimers: Map<string, NodeJS.Timeout> = new Map();
    private onChangeCallback?: (uri: vscode.Uri) => Promise<void>;

    constructor(private context: vscode.ExtensionContext) {}

    startWatching(callback: (uri: vscode.Uri) => Promise<void>) {
        this.onChangeCallback = callback;
        
        const config = vscode.workspace.getConfiguration('vision');
        const enabled = config.get<boolean>('watcher.enabled', true);
        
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

    private handleChange(uri: vscode.Uri) {
        const config = vscode.workspace.getConfiguration('vision');
        const debounceMs = config.get<number>('watcher.debounceMs', 1000);
        
        const key = uri.toString();
        
        if (this.debounceTimers.has(key)) {
            clearTimeout(this.debounceTimers.get(key)!);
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
