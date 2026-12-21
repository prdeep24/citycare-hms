<!-- pardeep:begin name=INSTALL.md version=1.0.0 -->
# Installing the Pardeep Protection SDK

## Requirements
- Python **3.11 or newer** (`python --version`).
- pip, and a virtual environment (recommended).
- Network access to `https://package.pardeeplabs.com` (SDK download) and `https://pypi.org` (its dependencies).

## Virtual environment
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

## Install through requirements.txt
Add this single line to `requirements.txt`:
```
-r https://package.pardeeplabs.com/requirements/pardeep.txt
```
then run `pip install -r requirements.txt`. That file contains the exact wheel URL and its SHA-256, so pip verifies the download. To pin a version, use `https://package.pardeeplabs.com/requirements/pardeep.txt?version=X.Y.Z` or copy the generated line into your own requirements file.

## Direct install
```
pip install -r https://package.pardeeplabs.com/requirements/pardeep.txt
```
Do not use `--index-url` alone: the package index contains only Pardeep packages, so the SDK's dependencies could not be found.

## Verify the installation
```
pardeep-protect --help
pardeep-protect doctor
```

## Upgrade
Re-run `pip install -U -r requirements.txt`, then `pardeep-protect ai check`. If instruction files are outdated, run `pardeep-protect ai init`.

## Troubleshooting
- `command not found`: the virtual environment is not active.
- Hash mismatch: the download changed. Do not bypass it; contact the package owner.
- Python too old: install Python 3.11+.
<!-- pardeep:end name=INSTALL.md -->
