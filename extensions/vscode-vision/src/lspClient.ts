import * as path from 'path';
import { workspace, ExtensionContext } from 'vscode';
import {
    LanguageClient,
    LanguageClientOptions,
    ServerOptions,
    TransportKind
} from 'vscode-languageclient/node';

let client: LanguageClient;

export function activateLSP(context: ExtensionContext) {
    const serverModule = context.asAbsolutePath(
        path.join('out', 'server', 'server.js')
    );

    const serverOptions: ServerOptions = {
        run: { module: serverModule, transport: TransportKind.ipc },
        debug: {
            module: serverModule,
            transport: TransportKind.ipc,
            options: { execArgv: ['--nolazy', '--inspect=6009'] }
        }
    };

    const clientOptions: LanguageClientOptions = {
        documentSelector: [{ scheme: 'file', pattern: '**/feature.spec.md' }],
        synchronize: {
            fileEvents: workspace.createFileSystemWatcher('**/feature.spec.md')
        }
    };

    client = new LanguageClient(
        'visionLanguageServer',
        'Vision Language Server',
        serverOptions,
        clientOptions
    );

    client.start();
}

export function deactivateLSP(): Thenable<void> | undefined {
    if (!client) {
        return undefined;
    }
    return client.stop();
}
