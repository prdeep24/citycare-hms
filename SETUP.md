<!-- pardeep:begin name=SETUP.md version=1.0.0 -->
# First-time project setup

Follow these steps in order. See `Pardeep-Setup.md` for details of each command.

## 1. Inspect
`pardeep-protect inspect` shows the framework, existing files and the proposed plan. Nothing is changed.

## 2. Configure
`pardeep-protect setup --full` previews every file it will create or merge, asks for approval (or use `--yes`), keeps a backup of anything it touches, and writes `.pardeep/integration-report.md`. Use `--dry-run` to preview only.

## 3. Choose the license
The SDK never picks a license for you. Pass `--license proprietary` or `--license mit`, or add your own `LICENSE` file. An existing `LICENSE` is never replaced.

## 4. Register
Ask the project owner for the registrar token, then run `pardeep-protect register --name ... --owner ...`. Store the project token that is printed as `PARDEEP_PROJECT_TOKEN` (environment variable only).

## 5. First release
```
pardeep-protect manifest generate 1.0.0
pardeep-protect sign
pardeep-protect release publish
pardeep-protect verify --remote
```

## 6. Check
`pardeep-protect ai check` and `pardeep-protect doctor` should report no problems. Add `.pardeep/backups/` and `.env` to `.gitignore`.
<!-- pardeep:end name=SETUP.md -->
