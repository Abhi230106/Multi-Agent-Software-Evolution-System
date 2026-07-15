const vscode = require('vscode');
const { exec } = require('child_process');

function activate(context) {

    let disposable = vscode.commands.registerCommand(

        'software-evolution.runAnalysis',

        function () {

            vscode.window.showInformationMessage(
                'Launching Autonomous Software Evolution Pipeline...'
            );

            const command = `
python agents/llm_refactor_agent/agent.py &&
python agents/validation_agent/agent.py &&
python agents/improvement_scoring/agent.py &&
python agents/evaluation_metrics/agent.py &&
python visualization/dashboard.py
`;

            exec(

                command,

                {

                    cwd: vscode.workspace.workspaceFolders[0].uri.fsPath

                },

                (error, stdout, stderr) => {

                    if (error) {

                        vscode.window.showErrorMessage(
                            `Pipeline failed: ${error.message}`
                        );

                        return;
                    }

                    if (stderr) {

                        vscode.window.showWarningMessage(
                            stderr
                        );
                    }

                    vscode.window.showInformationMessage(
                        'Pipeline completed successfully.'
                    );

                    const outputChannel = vscode.window.createOutputChannel(
                        'Software Evolution Pipeline'
                    );

                    outputChannel.show(true);

                    outputChannel.appendLine(
                        '----- OUTPUT -----\n'
                    );

                    outputChannel.appendLine(stdout);
                }
            );
        }
    );

    context.subscriptions.push(disposable);
}

function deactivate() {}

module.exports = {

    activate,

    deactivate
};