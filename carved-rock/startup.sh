#!/bin/sh
set -eu

if [ -f "$PWD/antenv/bin/activate" ]; then
  . "$PWD/antenv/bin/activate"
elif [ -f "$PWD/.venv/bin/activate" ]; then
  . "$PWD/.venv/bin/activate"
fi

exec gunicorn \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-1}" \
  --preload \
  --timeout "${GUNICORN_TIMEOUT:-120}" \
  --access-logfile - \
  --error-logfile - \
  app:app
