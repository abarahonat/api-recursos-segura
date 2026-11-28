#!/usr/bin/env bash
# Ejecuta localmente las mismas puertas del pipeline que no requieren Docker.
# Requisitos: Python 3.12+, opa y las herramientas de requirements-tools (ver README).
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p reportes
fallos=0
paso() { echo; echo "==> $1"; }

paso "1. Pruebas de controles"
python -m pytest -v --cov=app --cov-report=term || fallos=$((fallos+1))
python -m pytest -q tests/lab || true

paso "2. SAST (Semgrep)"
[ -d semgrep-rules ] || { git init -q semgrep-rules && git -C semgrep-rules fetch -q --depth 1 https://github.com/semgrep/semgrep-rules.git a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2 && git -C semgrep-rules checkout -q FETCH_HEAD; }
semgrep --test security/semgrep/ --metrics=off || fallos=$((fallos+1))
semgrep scan --metrics=off --config semgrep-rules/python --config security/semgrep/reglas-proyecto.yaml --json-output=reportes/semgrep.json app/ > /dev/null
python scripts/gates/semgrep_gate.py reportes/semgrep.json || fallos=$((fallos+1))

paso "3. SCA y SBOM"
pip-audit -r requirements.txt --disable-pip --format json -o reportes/pip-audit.json || fallos=$((fallos+1))

paso "4. Política OPA"
opa test security/opa -v || fallos=$((fallos+1))
python scripts/gates/opa_input.py Dockerfile requirements.txt > reportes/opa-input.json
opa eval --fail-defined -d security/opa/politicas.rego -i reportes/opa-input.json 'data.ci.politicas.deny[x]' --format raw || fallos=$((fallos+1))

paso "5. IaC (Checkov)"
checkov -d infra/terraform --config-file security/checkov.yaml || fallos=$((fallos+1))

echo; [ "$fallos" -eq 0 ] && echo "RESULTADO: todas las puertas locales aprobadas" || echo "RESULTADO: $fallos puerta(s) bloqueada(s)"
exit "$fallos"
