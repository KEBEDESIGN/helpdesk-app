#!/bin/bash
# ApplicationStart : lit la configuration dans Parameter Store (rien n'est dans le dépôt)
set -e
REGION=eu-west-1
aws ssm get-parameters-by-path --path /helpdesk --with-decryption --region "$REGION" \
  --query "Parameters[*].[Name,Value]" --output text \
  | awk -F'\t' '{n=$1; sub(".*/","",n); print toupper(n) "=" $2}' > /etc/helpdesk.env
chmod 600 /etc/helpdesk.env
# l'ancienne application du TP 2 occupe le port 5000 : on la remplace
systemctl stop gestion-web 2>/dev/null || true
systemctl disable gestion-web 2>/dev/null || true
systemctl enable helpdesk
systemctl restart helpdesk
