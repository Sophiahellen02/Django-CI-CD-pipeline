#!/usr/bin/env bash
set -Eeuo pipefail

commit_sha="${1:?approved SHA required}"
[[ "$commit_sha" =~ ^[a-f0-9]{40}$ ]] || { echo 'Invalid commit SHA' >&2; exit 2; }
[[ "$(git rev-parse HEAD)" == "$commit_sha" ]] || { echo 'Checkout does not match approved SHA' >&2; exit 2; }
: "${DJANGO_SECRET_KEY:?DJANGO_SECRET_KEY missing}"
: "${DJANGO_ALLOWED_HOSTS:?DJANGO_ALLOWED_HOSTS missing}"
root=/opt/django-cicd
release="$root/releases/$commit_sha"
mkdir -p "$root/releases" "$root/data" "$root/config"
if [[ -e "$release" ]]; then
  rm -rf -- "$release"
fi
mkdir -p "$release"
git archive HEAD | tar -xf - -C "$release"
python3 -m venv "$release/.venv"
"$release/.venv/bin/python" -m pip install -r "$release/requirements.txt"
chmod 700 "$root/config"
(umask 077; printf 'DJANGO_SECRET_KEY=%q\nDJANGO_ALLOWED_HOSTS=%q\nDJANGO_DB_PATH=%q\nDJANGO_DEBUG=false\nDEPLOY_VERSION=%q\n' \
  "$DJANGO_SECRET_KEY" "$DJANGO_ALLOWED_HOSTS" "$root/data/db.sqlite3" "$commit_sha" > "$root/config/app.env")
export DJANGO_DB_PATH="$root/data/db.sqlite3" DEPLOY_VERSION="$commit_sha"
if [[ -f "$DJANGO_DB_PATH" ]]; then
  cp -- "$DJANGO_DB_PATH" "$root/data/db-$commit_sha.bak"
fi
"$release/.venv/bin/python" "$release/manage.py" check
"$release/.venv/bin/python" "$release/manage.py" migrate --noinput
previous="$(readlink "$root/current" 2>/dev/null || true)"
ln -sfn "$release" "$root/current.next"
mv -Tf "$root/current.next" "$root/current"
sudo /usr/bin/supervisorctl stop django-cicd || true
if ! sudo /usr/bin/supervisorctl start django-cicd; then
  if [[ -n "$previous" ]]; then
    ln -sfn "$previous" "$root/current.next"
    mv -Tf "$root/current.next" "$root/current"
    sudo /usr/bin/supervisorctl start django-cicd || true
  fi
  exit 1
fi
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  if curl --fail --silent --show-error http://127.0.0.1:8000/health/ | "$release/.venv/bin/python" -c 'import json,sys; x=json.load(sys.stdin); assert x["status"]=="ok" and x["version"]==sys.argv[1]' "$commit_sha"; then
    echo "Deployed $commit_sha"
    exit 0
  fi
  sleep 2
done
if [[ -n "$previous" ]]; then
  ln -sfn "$previous" "$root/current.next"
  mv -Tf "$root/current.next" "$root/current"
  sudo /usr/bin/supervisorctl restart django-cicd
fi
echo 'Health check failed; previous release restored when available' >&2
exit 1
