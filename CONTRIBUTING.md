# Contributing

Contributions that improve reliability, accessibility, documentation, or support for read-only Classroom content are welcome.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m pytest
```

## Guidelines

- Keep the application compatible with Python 3.10 and newer.
- Preserve the read-only security model and never bypass Google access controls.
- Do not add telemetry, analytics, hosted credential collection, or hidden network services.
- Never commit real OAuth credentials, tokens, downloaded coursework, student data, or teacher data.
- Do not use mock course data in production code. Isolated fakes and mocks are appropriate in tests.
- Add or update offline tests for behavior changes.
- Keep user-facing errors actionable and avoid exposing tokens or credential contents.

Before opening a pull request, run:

```bash
python3 -m pytest
git status --short
```

Explain what changed, why it changed, and how you tested it.
