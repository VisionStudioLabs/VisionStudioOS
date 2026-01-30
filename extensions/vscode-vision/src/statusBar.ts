import * as vscode from 'vscode';

export class StatusBarManager {
    public statusBarItem: vscode.StatusBarItem;

    constructor() {
        this.statusBarItem = vscode.window.createStatusBarItem(
            vscode.StatusBarAlignment.Left,
            100
        );
        this.statusBarItem.command = 'vision.showDashboard';
        this.statusBarItem.show();
    }

    update(text: string, icon?: string) {
        if (icon) {
            this.statusBarItem.text = `${icon} ${text}`;
        } else {
            this.statusBarItem.text = text;
        }
        this.statusBarItem.show();
    }

    updateHealth(health: string, score: number) {
        let icon: string;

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

    showProgress(message: string) {
        this.statusBarItem.text = `$(sync~spin) ${message}`;
        this.statusBarItem.show();
    }

    showSuccess(message: string) {
        this.statusBarItem.text = `$(check) ${message}`;
        this.statusBarItem.show();
    }

    showError(message: string) {
        this.statusBarItem.text = `$(error) ${message}`;
        this.statusBarItem.show();
    }

    dispose() {
        this.statusBarItem.dispose();
    }
}
