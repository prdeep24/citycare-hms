<!-- pardeep:begin name=CLAUDE.md version=1.0.0 -->
# Claude instructions

## Read these first
- `Pardeep-Setup.md`: how Pardeep Protection works and every command.
- `AGENTS.md`: rules shared by all coding agents.
- `PROJECT-RULES.md`: mandatory development rules.
- `SECURITY.md`: secret handling and security requirements.

## How to work in this repository
- Inspect the repository before modifying code. Follow the established architecture, naming and test style.
- Make the smallest change that solves the task. Preserve existing behaviour, dependencies, and every license or copyright notice.
- Ask before destructive changes (deleting or replacing files, changing a license, rewriting configuration).
- Run the relevant tests and report the real results.

## Pardeep Protection rules
- Never invent Project IDs, Verification IDs, Release IDs, credentials, owner details or signatures.
- Never expose or commit tokens or private keys. The human supplies `PARDEEP_PROJECT_TOKEN` and the registrar token.
- After editing protected files, regenerate the manifest (`pardeep-protect manifest generate VERSION`) and verify. Do not hand-edit manifests or signatures.
- Say a release is verified only when `pardeep-protect verify` reports `AUTHENTIC`.
- Finish with a report of files created, modified and preserved, tests run, failures, and remaining manual steps.
<!-- pardeep:end name=CLAUDE.md -->
