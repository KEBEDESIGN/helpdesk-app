#!/bin/bash
# ValidateService : l'application doit répondre ET joindre la base (via Nginx)
for i in $(seq 1 15); do
  code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/ready || true)
  if [ "$code" = "200" ]; then
    echo "ValidateService OK (/ready = 200)"
    exit 0
  fi
  echo "Tentative $i : /ready = $code"
  sleep 4
done
echo "ValidateService ECHEC"
exit 1
