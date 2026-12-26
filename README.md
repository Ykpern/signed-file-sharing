# Signed File Access

A signed grant separates authorization metadata from a file itself. This demonstration shows signature checking, expiration and a separate lifecycle model using synthetic filenames.

[![Tests](https://github.com/Ykpern/signed-file-sharing/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/signed-file-sharing/actions/workflows/tests.yml)

## A grant at the expiry boundary

The first synthetic grant is checked just before expiry, the second at expiry, and the third is altered. One is accepted and two rejected. The independent registry ends with no active grants after the review and revocation step.

| Evidence in report | Observed value |
| --- | --- |
| Core accepted grant count (`accepted`) | `1` |
| Core rejected grant count (`rejected`) | `2` |
| Active grants remaining after simulated review revocation (`engineering_analysis.remaining_active`) | `0` |

`grants` supplies names, expiry/check times and an optional tamper flag for defensive test cases.

Input from [`examples/scenario.json`](examples/scenario.json):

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

## Signature validity is only one condition

The signature module issues and validates a timed grant with a keyed MAC. The scenario includes valid, expired and altered grants. The registry model independently tracks grant states and the effect of revoking active entries after review; it does not operate an actual file server.

The message authentication code detects alterations, while time and revocation state answer whether a grant remains usable. The registry models lifecycle decisions; it does not serve files.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`grant_signature.py`](grant_signature.py) | Issue and verify signed grants | `issue`, `verify` |
| [`grant_verification.py`](grant_verification.py) | Grant status report (scenario orchestration) | `base_run`, `run` |
| [`grant_lifecycle.py`](grant_lifecycle.py) | Model grant expiry and revocation | `Grant`, `Registry`, `analyze` |

## Boundaries of the checks

No file upload/download transport, secure key custody or production access-control system is implemented.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/signed-file-sharing.git
cd signed-file-sharing
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_grant_lifecycle.py`](test_grant_lifecycle.py) checks the sample invariants, including:

```python
self.assertEqual(report['remaining_active'], 0)
self.assertIn('invalid', [r['status'] for r in report['grants']])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_grant_signature.py
python test_grant_verification.py
python test_server.py
python test_grant_lifecycle.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Adjust the validation time near expiry and inspect the reported lifecycle state using only synthetic grants.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
