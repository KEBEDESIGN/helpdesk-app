#!/bin/bash
# ApplicationStop : arrête l'application si elle tourne
systemctl stop helpdesk 2>/dev/null || true
exit 0
