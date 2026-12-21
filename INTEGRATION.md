<!-- pardeep:begin name=INTEGRATION.md version=1.0.0 -->
# Integrating Pardeep Protection into a Python project

The SDK works on files and the command line; it does not need to be imported by your application. Optionally, your app can show its ownership information using `OWNERSHIP.json`. Only expose public fields (never tokens).

## General Python application
```python
import json
from pathlib import Path

def load_ownership(root: Path) -> dict:
    data = json.loads((root / "OWNERSHIP.json").read_text(encoding="utf-8"))
    keys = ("project_id", "verification_id", "project_name", "owner_name", "official_verification_url")
    return {k: data.get(k) for k in keys}
```

## FastAPI
```python
import json
from pathlib import Path
from fastapi import FastAPI

app = FastAPI()
_OWN = json.loads((Path(__file__).resolve().parent.parent / "OWNERSHIP.json").read_text(encoding="utf-8"))

@app.get("/ownership")
def ownership():
    return {k: _OWN.get(k) for k in ("project_id", "verification_id", "project_name", "owner_name")}
```

## Flask
```python
import json
from pathlib import Path
from flask import Flask, jsonify

app = Flask(__name__)
_OWN = json.loads((Path(app.root_path).parent / "OWNERSHIP.json").read_text(encoding="utf-8"))

@app.get("/ownership")
def ownership():
    return jsonify({k: _OWN.get(k) for k in ("project_id", "verification_id", "project_name", "owner_name")})
```

## Django
```python
# views.py
import json
from django.conf import settings
from django.http import JsonResponse

def ownership(request):
    data = json.loads((settings.BASE_DIR / "OWNERSHIP.json").read_text(encoding="utf-8"))
    return JsonResponse({k: data.get(k) for k in ("project_id", "verification_id", "project_name", "owner_name")})
```

## Footer verification link
Show the IDs from `OWNERSHIP.json` and link to `https://verify.pardeep.org/record/<verification_id>`. Never hard-code IDs: read them from the file.

## CLI usage and API communication
Registration, release publishing and remote verification talk to `https://verify.pardeep.org/api/v1/` over HTTPS using a bearer token from the `PARDEEP_PROJECT_TOKEN` environment variable. Releases are signed locally; only the manifest (paths and hashes) and signature are sent.

## Release verification
Run `pardeep-protect verify --remote` in CI before deploying. Fail the pipeline unless the status is `AUTHENTIC`.
<!-- pardeep:end name=INTEGRATION.md -->
