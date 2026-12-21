<!-- pardeep:begin name=Pardeep-Setup.md version=1.0.0 -->
# Pardeep Protection: Setup Guide

This is the primary reference for Pardeep Protection in this project. `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and `.github/copilot-instructions.md` all point here. Read it fully before making protection-related changes.

## What Pardeep Protection does
The Pardeep Protection SDK (`pardeep-protection-sdk`) gives a project:
- **Ownership metadata** (`OWNERSHIP.json`, `COPYRIGHT`, `NOTICE`, `LICENSE`).
- **A signed manifest**: SHA-256 hashes of protected files, signed with an Ed25519 key.
- **Release registration** with https://verify.pardeep.org, which stores only metadata, hashes and signatures. Source code is never uploaded.
- **Integrity verification**: any added, deleted, renamed or modified protected file is detected.
- **AI-agent instructions** (these files) so every assistant follows the same rules.

## Before you start
1. Python 3.11 or newer, and a virtual environment (see `INSTALL.md`).
2. The SDK installed: `pardeep-protect --help` must work.
3. For registration you need a **registrar token** from the project owner. Ask the human. Never create, guess or look for one.
4. A signing key. `pardeep-protect keygen` creates it on the owner's machine (`~/.pardeep/keys`, private file, never committed).

## Commands
| Command | Purpose |
|---|---|
| `pardeep-protect inspect` | Inspect the project and show the integration plan. Changes nothing. |
| `pardeep-protect setup` | Create `pardeep-protection.toml` only. |
| `pardeep-protect setup --ai` | Add the AI instruction files (merges with existing ones, with approval). |
| `pardeep-protect setup --full` | Inspect, AI files, ownership files, checks, and an integration report. |
| `pardeep-protect ai init` / `ai check` | Create or check the AI instruction files. |
| `pardeep-protect register` | Register the project and receive its Project ID and Verification ID. |
| `pardeep-protect manifest generate VERSION` | Hash protected files into `pardeep-manifest.json`. |
| `pardeep-protect hash` | Print SHA-256 hashes of protected files. |
| `pardeep-protect sign` | Sign the manifest into `pardeep-signature.json`. |
| `pardeep-protect release publish [VERSION]` | Register the signed release with the server. |
| `pardeep-protect verify [--remote]` | Verify signature and files (`--remote` compares with the server record). |
| `pardeep-protect status` | Show the project's registered status. |
| `pardeep-protect doctor` | Diagnose installation, configuration and connectivity. |
| `pardeep-protect rollback` | Undo the last SDK file changes. |

Add `--dry-run` to preview and `--yes` to approve non-destructive changes without prompting.

## Registering the project
```
pardeep-protect register --name "Project name" --owner "Owner name"
```
The server returns the Project ID (`PK-PROJ-...`), the Verification ID (`PK-VRF-...`) and a **project token shown once**. Give the token to the human to store as the `PARDEEP_PROJECT_TOKEN` environment variable. Never write it into a file, commit it or print it in logs. Never invent IDs.

## Ownership metadata
`OWNERSHIP.json` holds the project name, owner, license and the IDs returned by registration. Fields that are unknown stay `null`. Do not fill in owner details the human has not supplied. Never remove or weaken existing copyright or license notices.

## Generating a manifest and signing
```
pardeep-protect manifest generate 1.0.0
pardeep-protect sign
```
The manifest lists every protected file with its SHA-256. If any protected file changes afterwards, `sign` refuses: regenerate first. Never edit `pardeep-manifest.json` or `pardeep-signature.json` by hand.

## Verifying integrity
```
pardeep-protect verify
pardeep-protect verify --remote
```
Statuses: `AUTHENTIC`, `MODIFIED`, `FILE_DELETED`, `FILE_ADDED`, `FILE_RENAMED`, `INVALID_SIGNATURE`, `REVOKED`, `UNVERIFIED`. Only report a release as verified when the command says `AUTHENTIC`.

## Publishing a release
```
export PARDEEP_PROJECT_TOKEN=...      # set by the human, not by you
pardeep-protect release publish 1.0.0
```
Versions are immutable: a registered version can never be replaced. Use a new version number for new code. Report the Release ID printed by the server; do not make one up.

## Handling errors
- **403 / invalid credentials**: the token is wrong or missing. Ask the human; do not retry with guesses.
- **409 version exists**: choose a new version.
- **422 signature or key problem**: run `pardeep-protect doctor`; the key may not be registered.
- **files changed since manifest**: run `manifest generate` again, then `sign`.
- **Server unreachable**: say so. Never claim registration or verification succeeded.
- Anything unexpected: stop, show the exact error to the human, and do not work around a security check.

## Rules for AI agents
Follow `PROJECT-RULES.md` and `SECURITY.md`. In short: inspect first, preserve existing code and notices, never expose secrets, ask before destructive changes, run the tests, and report exactly what you created, modified and preserved.
<!-- pardeep:end name=Pardeep-Setup.md -->
