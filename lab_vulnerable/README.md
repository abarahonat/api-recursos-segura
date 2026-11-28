# VARIANTE VULNERABLE DE DEMOSTRACIÓN — NO DESPLEGAR

Reproduce la versión 1.0.0 de la API tal como estaba antes de la remediación, para comparar
el antes y el después en condiciones equivalentes. Solo debe ejecutarse en `127.0.0.1`, con
datos ficticios, y nunca se publica en la imagen de contenedor (ver `.dockerignore`).

| Defecto | Endpoint | Corrección en la versión segura |
|---|---|---|
| D1 · BOLA/IDOR (CWE-639) | `GET /recursos/{id}` | `app/authz.py::autorizar_lectura` |
| D2 · SQL Injection (CWE-89) | `GET /recursos/buscar?q=` | `app/db.py::buscar_recursos` (consulta parametrizada) |

Ejecución aislada: `uvicorn lab_vulnerable.main:create_app --factory --host 127.0.0.1 --port 8001`
