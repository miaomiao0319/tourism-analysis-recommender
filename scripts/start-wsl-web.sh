#!/bin/sh
if ! test -x .venv/bin/python; then
    echo 'The WSL project Python environment is missing or broken.' >&2
    echo 'Run uv sync --locked --group web in this project directory inside WSL, or use Start-Shanhe-Atlas.cmd -Demo.' >&2
    exit 1
fi
exec .venv/bin/python -m scripts.web --open-browser
