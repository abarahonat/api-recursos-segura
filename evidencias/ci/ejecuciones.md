# Ejecuciones del pipeline vinculadas a commits

Repositorio: https://github.com/abarahonat/api-recursos-segura — workflow `.github/workflows/seguridad.yml`

| Ejecución | Commit | Cambio | Resultado | Puertas |
|---|---|---|---|---|
| [46093884364](https://github.com/abarahonat/api-recursos-segura/actions/runs/46093884364) | `fd3c542` | API 1.0.0 (sin remediar) + pipeline | **Bloqueada** | Pruebas ✗ · SAST ✗ · SCA ✓ · OPA/IaC ✗ · Imagen/DAST ✗ |
| [46094323496](https://github.com/abarahonat/api-recursos-segura/actions/runs/46094323496) | `b235bfc` | Remediación D1 (BOLA) y D2 (SQLi); imagen, dependencias e IaC | **Aprobada** | Todas ✓ (advertencias: Semgrep 3, Trivy HIGH corregible, OPA W-01, Checkov 4) |
| [46094813635](https://github.com/abarahonat/api-recursos-segura/actions/runs/46094813635) | `1c0301b` | Base por digest, parches Debian, sin pip | **Aprobada** | Todas ✓ (advertencias: Semgrep 3, Checkov 4) |
| [46095407630](https://github.com/abarahonat/api-recursos-segura/actions/runs/46095407630) | `a85704f` | Evidencias y documentación | **Bloqueada** | Puerta 4 ✗: `opa test` no pudo cargar las entradas JSON guardadas dentro de `security/opa/` |

Ejecuciones posteriores: https://github.com/abarahonat/api-recursos-segura/actions (listado con `python scripts/ci_ejecuciones.py abarahonat/api-recursos-segura`).

Los registros completos de cada job están en `run_<id>_<commit>/`.
