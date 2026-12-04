#!/usr/bin/env bash
set -Eeuo pipefail

expected_sha="${1:?expected commit SHA required}"
[[ "$expected_sha" =~ ^[a-f0-9]{40}$ ]] || { echo 'Invalid commit SHA' >&2; exit 2; }

export DJANGO_SECRET_KEY='ci-smoke-only'
export DJANGO_ALLOWED_HOSTS='127.0.0.1'
export DJANGO_DEBUG=false
export DEPLOY_VERSION="$expected_sha"

gunicorn config.wsgi:application --bind 127.0.0.1:8765 --workers 1 --log-level warning &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true; wait "$server_pid" 2>/dev/null || true' EXIT

for attempt in {1..20}; do
  if curl --fail --silent --show-error http://127.0.0.1:8765/health/ 2>/dev/null |
    python -c 'import json,sys; response=json.load(sys.stdin); assert response["status"]=="ok" and response["version"]==sys.argv[1]' "$expected_sha" 2>/dev/null; then
    echo "Gunicorn health check passed for $expected_sha"
    exit 0
  fi
  if ! kill -0 "$server_pid" 2>/dev/null; then
    echo 'Gunicorn stopped before the health check passed' >&2
    exit 1
  fi
  sleep 1
done

echo 'Gunicorn health check timed out' >&2
exit 1
