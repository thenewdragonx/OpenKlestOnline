#!/usr/bin/env bash
# Подготовка приложения без изменения действующего VirtualHost.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${OPENKLEST_SECRET_KEY:?Укажите секретный ключ}"
CATALOG=${1:?Укажите путь к распакованному каталогу JSON}
python3.12 -m venv ../venv
../venv/bin/python -m pip install -r requirements.txt
../venv/bin/python -m okformat.compact "$CATALOG"
../venv/bin/python manage.py collectstatic --noinput
../venv/bin/python -m okformat.precompress "$CATALOG" public_static
../venv/bin/python manage.py check
