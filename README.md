# Signed File Access

[![Tests](https://github.com/Ykpern/signed-file-sharing/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/signed-file-sharing/actions/workflows/tests.yml)

A signed grant separates authorization metadata from a file itself. This demonstration shows signature checking, expiration and a separate lifecycle model using synthetic filenames.

## How it works

The signature module issues and validates a timed grant with a keyed MAC. The scenario includes valid, expired and altered grants. The registry model independently tracks grant states and the effect of revoking active entries after review; it does not operate an actual file server.

### Grant state evaluation

The registry branch models grant validity and expiry, followed by simulated revocation of entries marked active; actual signature checking is part of the primary workflow.

```mermaid
flowchart TD
    A["Synthetic grant records"] --> B["Read grant name and expiry"]
    B --> C{"Duplicate grant name?"}
    C -->|Yes| X["Reject duplicate"]
    C -->|No| P["Create registry entry"]
    P --> D{"Signature validation flag valid?"}
    D -->|No| E["Invalid"]
    D -->|Yes| F{"Grant already revoked?"}
    F -->|Yes| G["Revoked"]
    F -->|No| H{"Check time at or past expiry?"}
    H -->|Yes| I["Expired"]
    H -->|No| J["Active"]
    E --> K["Record grant outcome"]
    G --> K
    I --> K
    J --> K
    K --> L{"More grants?"}
    L -->|Yes| B
    L -->|No| M["Revoke active entries after simulated review"]
    M --> N["Grant lifecycle report"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/signed-file-sharing.git
cd signed-file-sharing
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`grants` supplies names, expiry/check times and an optional tamper flag for defensive test cases.

| Field | Shape in the fixture |
| --- | --- |
| `grants` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "grants": [
    {
      "name": "one.txt",
      "expires": 10,
      "now": 9
    },
    {
      "name": "two.txt",
      "expires": 10,
      "now": 10
    },
    {
      "name": "three.txt",
      "expires": 10,
      "now": 1,
      "tamper": true
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `accepted` | Core accepted grant count | `1` |
| `rejected` | Core rejected grant count | `2` |
| `engineering_analysis.remaining_active` | Active grants remaining after simulated review revocation | `0` |

The `engineering_analysis` section comes from `grant_lifecycle.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Adjust the validation time near expiry and inspect the reported lifecycle state using only synthetic grants.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`grant_signature.py`](grant_signature.py) | Issue and verify signed grants. |
| [`grant_verification.py`](grant_verification.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`grant_lifecycle.py`](grant_lifecycle.py) | Model grant expiry and revocation. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `grant_lifecycle.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_grant_lifecycle.py`](test_grant_lifecycle.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['remaining_active'], 0)
self.assertIn('invalid', [r['status'] for r in report['grants']])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_grant_signature.py
python test_grant_verification.py
python test_server.py
python test_grant_lifecycle.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No file upload/download transport, secure key custody or production access-control system is implemented.
