#!/bin/sh
set -eu

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 was not found. Install Python 3.10 or newer from https://python.org/downloads/macos/"
    exit 1
fi

if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Python 3.10 or newer is required. Current version: $(python3 --version 2>&1)"
    exit 1
fi

echo "Creating the private Python environment..."
python3 -m venv .venv

echo "Installing Google Classroom Downloader..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .

echo
echo "Setup complete."
echo "Next: create credentials.json using the README instructions, then run ./run.sh"
