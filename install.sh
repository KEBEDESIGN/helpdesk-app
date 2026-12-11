#!/bin/bash
# AfterInstall : environnement Python + service systemd
set -e
APP=/opt/helpdesk
cd "$APP"
chown -R ec2-user:ec2-user "$APP"
[ -d venv ] || sudo -u ec2-user python3 -m venv venv
sudo -u ec2-user "$APP/venv/bin/pip" install --quiet -r requirements.txt
cat > /etc/systemd/system/helpdesk.service <<UNIT
[Unit]
Description=HelpDesk (Flask + Gunicorn)
After=network.target

[Service]
User=ec2-user
Group=ec2-user
WorkingDirectory=$APP
EnvironmentFile=/etc/helpdesk.env
ExecStart=$APP/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:5000 wsgi:app
Restart=always

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
