#!/usr/bin/env bash
set -Eeuo pipefail
root=/opt/django-cicd
set -a
# This file is created by the deployment job with mode 0600.
source "$root/config/app.env"
set +a
release="$(readlink -f "$root/current")"
export DEPLOY_VERSION="${release##*/}"
exec "$release/.venv/bin/gunicorn" config.wsgi:application --chdir "$release" --bind 0.0.0.0:8000 --workers 2
