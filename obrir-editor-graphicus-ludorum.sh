#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1

if command -v python3 >/dev/null 2>&1; then
    exec python3 -B editor_graphicus_ludorum.py
fi

if command -v python >/dev/null 2>&1; then
    exec python -B editor_graphicus_ludorum.py
fi

printf '%s\n' "No he trobat Python. Instal.la Python 3 i torna-ho a provar."
exit 1
