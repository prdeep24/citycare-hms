<!-- pardeep:begin name=SECURITY.md version=1.0.0 -->
# Security requirements

## Secret management
- Secrets: the registrar token, the project token (`PARDEEP_PROJECT_TOKEN`), publishing tokens and private signing keys.
- Keep them in environment variables or a secret manager. Never commit, print, log or paste them into chat or issue trackers.
- Private signing keys live in `~/.pardeep/keys` (mode 600) on the owner's trusted machine. They never belong in the repository or in a server that does not need them.
- `pardeep-protection.toml` and `OWNERSHIP.json` contain no secrets. If you ever see a secret in them, remove it and rotate it.

## Authentication and API tokens
- Tokens are sent only over HTTPS. Use the narrowest token that works and revoke any token that may have leaked.
- If a signing key may be compromised, tell the platform owner immediately so it can be revoked.

## Safe file handling
- The SDK refuses to write outside the project or through symlinks, backs up files before modifying them, and logs changes to `.pardeep/integration-log.jsonl` (`pardeep-protect rollback` undoes them).
- Manifests exclude virtual environments, caches, `.env` files and key files by default.

## Dependency checking
- Pin dependency versions for production. Run `pardeep-protect doctor` and your own vulnerability scanner (for example `pip-audit`) regularly.
- Never auto-upgrade or uninstall dependencies without approval.

## Secure configuration
- Use HTTPS everywhere. Keep `.env` out of version control. Restrict file permissions on any file that holds credentials.

## Digital signature verification
- Verify before you trust: `pardeep-protect verify --remote` compares your files with the server's registered release. Local-only verification trusts the public key stored on your machine and is weaker.

## Reporting security problems
Report vulnerabilities privately to the project owner (see the contact details in your project's own security policy). Do not open public issues for undisclosed vulnerabilities. Include steps to reproduce and the affected version.
<!-- pardeep:end name=SECURITY.md -->
