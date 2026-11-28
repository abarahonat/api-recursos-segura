# API de recursos internos: auditoría, remediación y controles automatizados

API REST (FastAPI + SQLite) que gestiona solicitudes de recursos internos de una organización.
Proyecto de laboratorio del curso Seguridad en Aplicaciones (MASI, UMG). Todas las cuentas y
datos son ficticios.

## Funcionalidad y superficie

| Método y ruta | Autenticación | Regla de acceso |
|---|---|---|
| `POST /auth/token` | Usuario y contraseña | Emite un JWT HS256 de 15 minutos (`iss`, `aud`, `exp`) |
| `GET /recursos` | Bearer | Solo los recursos del solicitante |
| `GET /recursos/{id}` | Bearer | Propietario o supervisor; si no, 404 |
| `GET /recursos/buscar?q=` | Bearer | Busca en los recursos propios (entrada del cliente) |
| `POST /recursos` | Bearer | Crea un recurso; el propietario se toma del token |
| `POST /recursos/{id}/aprobar` | Bearer | Solo supervisor y nunca sobre una solicitud propia |
| `GET /salud` | — | Estado del servicio |

Identidades de prueba: `ana` / `Lab-Ana-2026!` y `bruno` / `Lab-Bruno-2026!` (empleados),
`carla` / `Lab-Carla-2026!` (supervisora).

## Estructura

```
app/                    versión corregida (la única que se empaqueta en la imagen)
lab_vulnerable/         VARIANTE VULNERABLE 1.0.0, aislada; solo para reproducir D1 y D2
tests/seguridad/        pruebas de controles (puerta bloqueante del pipeline)
tests/lab/              reproducción de defectos y retest en condiciones equivalentes
security/semgrep/       reglas propias de Semgrep y sus casos de prueba
security/opa/           política Rego y pruebas (permitido / denegado)
security/zap/           umbral de alertas de ZAP Baseline
security/checkov.yaml   umbral de IaC
infra/terraform/        infraestructura de referencia (solo análisis estático)
scripts/gates/          scripts que convierten resultados en decisiones de bloqueo
.github/workflows/      pipeline de seguridad (GitHub Actions)
evidencias/             reportes generados por las ejecuciones
docs/                   arquitectura y documentación técnica
```

## Ejecución local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt     # versiones fijadas con hash
export JWT_SECRET="$(python -c 'import secrets;print(secrets.token_urlsafe(48))')"
uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Con trazas de ejecución: `TRACE_FILE=evidencias/dast/trazas.jsonl uvicorn ...` y luego
`python scripts/traza_solicitud.py http://127.0.0.1:8000 evidencias/dast/trazas.jsonl`.

Contenedor:

```bash
docker build -t api-recursos .
docker run --rm -p 127.0.0.1:8000:8000 -e JWT_SECRET="$(openssl rand -base64 48)" api-recursos
```

Variante vulnerable (solo en 127.0.0.1): `uvicorn lab_vulnerable.main:create_app --factory --host 127.0.0.1 --port 8001`.

## Reproducción de los controles

```bash
python -m venv .venv-tools && .venv-tools/bin/pip install -r requirements-tools.txt   # herramientas aisladas
python -m pytest -v                       # pruebas de controles
python -m pytest -v tests/lab             # reproducción de D1 (BOLA) y D2 (SQLi) y retest
./scripts/reproducir_defectos.sh          # mismo antes/después por HTTP (instancias en 8001 y 8000)
./scripts/verificar_local.sh              # pruebas + Semgrep + pip-audit + OPA + Checkov
semgrep --test security/semgrep/          # casos de las reglas propias
opa test security/opa -v                  # casos permitido / denegado de la política
python scripts/sbom_buscar.py evidencias/sbom/sbom.cdx.json starlette
python scripts/ci_ejecuciones.py abarahonat/api-recursos-segura   # ejecuciones y resultado por puerta
```

Trivy y ZAP Baseline se ejecutan en el job `contenedor` del pipeline (requieren Docker).

## Evidencias

- `evidencias/ci/ejecuciones.md`: ejecución bloqueada (`fd3c542`) y aprobadas (`b235bfc`, `1c0301b`), con enlaces y registros.
- `evidencias/sast`, `sca`, `sbom`, `dast`, `iac`, `opa`, `pruebas`, `contenedor`: reportes generados.
- `docs/riesgos_y_requisitos.md`: amenazas y requisitos verificables (ASVS 5.0.0).
- `infra/lab_inseguro/`: condición insegura de IaC usada para la demostración con Checkov (no se aprovisiona).

## Puertas de seguridad del pipeline

| Puerta | Bloquea (falla el job) | Solo advierte (`::warning`) |
|---|---|---|
| Pruebas | Cualquier prueba de `tests/seguridad` fallida | Reproducción de defectos (`tests/lab`) |
| SAST | Semgrep: severidad ERROR y categoría `security`; casos de reglas propias fallidos | Hallazgos de mantenibilidad o buenas prácticas |
| SCA | Vulnerabilidad conocida en dependencias de ejecución | Vulnerabilidad en dependencias de desarrollo |
| OPA | Contenedor como root, imagen `latest`, dependencia sin versión o sin hash, `ADD` remoto | Imagen sin digest, sin `HEALTHCHECK` |
| IaC | Checkov `hard-fail-on` (exposición pública, cifrado, versionado) | Demás controles de Checkov |
| Imagen | Trivy: CRITICAL con corrección disponible | HIGH con corrección disponible |
| DAST | ZAP: alertas marcadas FAIL en `security/zap/reglas.tsv` | Alertas WARN |
