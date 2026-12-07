#!/bin/sh
set -eu

cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "The application is not installed yet. Run ./setup.sh first."
    exit 1
fi

exec .venv/bin/python -m classroom_downloader "$@"
