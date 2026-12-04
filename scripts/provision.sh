#!/usr/bin/env bash
set -Eeuo pipefail
[[ "$(id -u)" == 0 ]] || { echo 'Run as root' >&2; exit 2; }
apt-get update
apt-get install -y python3 python3-venv python3-pip git curl ca-certificates supervisor sudo
id github-runner >/dev/null 2>&1 || useradd --create-home --shell /bin/bash github-runner
install -d -o github-runner -g github-runner -m 750 /opt/django-cicd
install -d -o github-runner -g github-runner -m 750 /opt/django-cicd/releases /opt/django-cicd/data
install -d -o github-runner -g github-runner -m 700 /opt/django-cicd/config
install -d -o github-runner -g github-runner -m 750 /home/github-runner/actions-runner
install -o github-runner -g github-runner -m 750 scripts/start.sh /opt/django-cicd/start.sh
cat >/etc/supervisor/conf.d/django-cicd.conf <<'CONF'
[program:django-cicd]
command=/opt/django-cicd/start.sh
directory=/opt/django-cicd
user=github-runner
autostart=false
autorestart=true
startsecs=2
stdout_logfile=/var/log/django-cicd.log
stderr_logfile=/var/log/django-cicd-error.log
CONF
supervisorctl reread
supervisorctl update
cat >/etc/sudoers.d/django-cicd-runner <<'SUDOERS'
github-runner ALL=(root) NOPASSWD: /usr/bin/supervisorctl start django-cicd, /usr/bin/supervisorctl stop django-cicd, /usr/bin/supervisorctl restart django-cicd
SUDOERS
chmod 440 /etc/sudoers.d/django-cicd-runner
visudo -cf /etc/sudoers.d/django-cicd-runner
