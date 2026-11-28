#!/usr/bin/env bash
# Reproduce D1 (BOLA) y D2 (SQLi) contra la variante vulnerable (8001) y la versión corregida (8000).
# Requiere ambas instancias en 127.0.0.1 (ver lab_vulnerable/README.md), curl y jq.
set -u
for P in 8001 8000; do
  [ "$P" = 8001 ] && echo "### ANTES: variante vulnerable (lab_vulnerable, 127.0.0.1:8001)" || echo "### DESPUÉS: versión corregida (app, 127.0.0.1:8000)"
  TOKEN=$(curl -s -X POST "localhost:$P/auth/token" -H "Content-Type: application/json" \
          -d '{"usuario":"ana","contrasena":"Lab-Ana-2026!"}' | jq -r .access_token)
  echo "\$ curl localhost:$P/recursos/3   # D1: ana solicita el recurso 3 (de bruno)"
  curl -s -w " -> HTTP %{http_code}\n" "localhost:$P/recursos/3" -H "Authorization: Bearer $TOKEN"
  echo "\$ curl -G localhost:$P/recursos/buscar --data-urlencode \"q=x' OR '1'='1' --\" | jq -c '[.[] | {id, propietario_id, titulo}]'   # D2"
  curl -s -G "localhost:$P/recursos/buscar" --data-urlencode "q=x' OR '1'='1' --" -H "Authorization: Bearer $TOKEN" \
    | jq -c '[.[] | {id, propietario_id, titulo}]'
  echo
done
