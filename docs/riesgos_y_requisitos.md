# Amenazas y requisitos verificables

## Matriz de amenazas

| ID | Activo | Condición de riesgo | Impacto | Control |
|---|---|---|---|---|
| A1 | Recursos de otros usuarios | El endpoint consulta por identificador sin verificar el propietario (BOLA/IDOR) | Divulgación de datos internos de cualquier empleado | Autorización central por objeto (`app/authz.py`) |
| A2 | Base de datos | Término de búsqueda concatenado en SQL | Lectura de todos los recursos o de la tabla de usuarios | Consulta parametrizada y escape de comodines |
| A3 | Identidad / sesión | Token alterado, sin firma (`alg=none`), vencido o de otra audiencia | Suplantación y elevación a supervisor | JWT con lista de algoritmos, firma, `iss`, `aud`, `exp` |
| A4 | Integridad del flujo de aprobación | Un empleado aprueba o un supervisor aprueba su propia solicitud | Fraude interno | Rol + separación de funciones (`autorizar_aprobacion`) |
| A5 | Cadena de suministro (paquetes, imagen, acciones de CI) | Dependencia o acción comprometida o sin fijar | Ejecución de código no confiable, robo de secretos de CI | Hashes, SBOM, pip-audit, Trivy, acciones fijadas por SHA, OPA |
| A6 | Contenedor e infraestructura | Ejecución como root, puertos/buckets públicos | Escalamiento y exposición de datos | Usuario 10001, OPA D-01, Checkov hard-fail |

## Requisitos de seguridad (OWASP ASVS 5.0.0)

| ID | Requisito | ASVS | Criterio de comprobación |
|---|---|---|---|
| RS-1 | Un usuario solo accede a los recursos de los que es propietario (salvo supervisor) y la respuesta omite campos internos | 8.2.2 (L1), 8.3.1 (L1), 15.3.1 (L1) | `test_p1`, `test_p2`; GET de recurso ajeno → 404 idéntico a inexistente |
| RS-2 | Solo el supervisor aprueba, nunca su propia solicitud | 8.2.1 (L1) | `test_p5`, `test_p5b`, `test_p5c` → 403/409 |
| RS-3 | Los tokens se validan por MAC, algoritmo permitido, vigencia y audiencia | 9.1.1, 9.1.2, 9.2.1 (L1); 9.2.3 (L2) | `test_p3` (9 variantes) → 401 |
| RS-4 | Entradas validadas en el servidor con lista positiva y consultas parametrizadas | 2.2.1, 2.2.2, 1.2.4 (L1) | `test_p4*` → 422 / lista vacía; Semgrep `sql-construida-dinamicamente`; ZAP API Scan sin SQLi |
| RS-5 | Inventario SBOM y componentes sin vulnerabilidades conocidas fuera de plazo | 15.1.2 (L2), 15.2.1 (L1) | SBOM CycloneDX válido; pip-audit y Trivy sin hallazgos bloqueantes en el pipeline |
