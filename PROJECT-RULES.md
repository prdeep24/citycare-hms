<!-- pardeep:begin name=PROJECT-RULES.md version=1.0.0 -->
# Mandatory project rules

These rules apply to every human and AI contributor.

## Preserve
1. Preserve existing code and functionality.
2. Preserve existing `LICENSE`, `COPYRIGHT`, `NOTICE` and third-party notices.
3. Do not remove or weaken ownership metadata (`OWNERSHIP.json`).

## Protect
4. Do not upload project source code to any service without explicit authorization from the owner.
5. Never commit secrets: tokens, private keys, `.env` files.
6. Never modify generated manifests or signatures manually. Regenerate with `pardeep-protect manifest generate` and `pardeep-protect sign`, then verify.
7. Do not claim a release is verified unless `pardeep-protect verify` reports `AUTHENTIC`.
8. Never invent Project IDs, Verification IDs, Release IDs, credentials or owner details.

## Change safely
9. Obtain approval before destructive changes (deleting files, replacing a license, rewriting configuration).
10. Use a new version number for every new release; registered versions are immutable.
11. Maintain automated tests and run them before publishing a release.
12. Record what changed: report files created, modified and preserved.
<!-- pardeep:end name=PROJECT-RULES.md -->
