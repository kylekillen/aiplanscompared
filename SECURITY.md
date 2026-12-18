# Security

## What this repository holds

Code, generated results and documentation. It holds no secrets, keys, tokens or personal data, and none should ever be committed. Source documents are not stored here; `make sources` downloads them from public links and checks their sha256 against `sources/MANIFEST.json`.

## Continuous integration

The CI workflow (`.github/workflows/ci.yml`) runs only on `pull_request` and on pushes to `main`, never on `pull_request_target`. It has read-only repository permissions (`contents: read`), uses no secrets, does not keep checkout credentials, and pins every third-party action to a full commit SHA.

## Reporting a vulnerability

Please report security problems privately, not in a public issue: use GitHub's private vulnerability reporting on this repository (the "Report a vulnerability" button under the Security tab). Include what you found, how to reproduce it and what it affects. We will acknowledge the report and tell you what we plan to do.

Errors in the model's numbers or in how a plan is described are not security issues; please file them as public issues so others can see the correction.
