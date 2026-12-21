<!-- pardeep:begin name=copilot-instructions.md version=1.0.0 -->
# GitHub Copilot instructions

Read `Pardeep-Setup.md` (setup reference) and `PROJECT-RULES.md` (mandatory rules) before suggesting protection-related changes.

## Code and architecture
- Follow the existing project architecture, style and conventions.
- Avoid unnecessary new dependencies.
- Test generated or modified code; suggest tests with new behaviour.

## Ownership and licensing
- Preserve all license, copyright and third-party notices.
- Do not overwrite existing project configuration without permission.
- Never invent Project IDs, Verification IDs, Release IDs, owners or credentials.

## Security
- Never expose or hard-code secrets, tokens or private keys.
- Do not suggest uploading source code to external services.
- Do not edit `pardeep-manifest.json` or `pardeep-signature.json` by hand; regenerate with `pardeep-protect`.
<!-- pardeep:end name=copilot-instructions.md -->
