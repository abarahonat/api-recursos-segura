"""Reconstruye el recorrido interno de una solicitud a partir de las trazas OpenTelemetry.

1. Iniciar la API con trazas:  TRACE_FILE=evidencias/dast/trazas.jsonl uvicorn app.main:create_app --factory
2. Ejecutar:  python scripts/traza_solicitud.py http://127.0.0.1:8000 evidencias/dast/trazas.jsonl
Hace dos solicitudes reales de ana (recurso propio y ajeno) y muestra el árbol de spans de cada una.
"""
import json
import sys
import time

import httpx

base, archivo = sys.argv[1], sys.argv[2]
tok = httpx.post(f"{base}/auth/token", json={"usuario": "ana", "contrasena": "Lab-Ana-2026!"}).json()["access_token"]
h = {"Authorization": f"Bearer {tok}"}
solicitudes = []
for ruta in ("/recursos/1", "/recursos/3"):
    r = httpx.get(base + ruta, headers=h)
    solicitudes.append((ruta, r.status_code, r.headers.get("x-request-id")))
time.sleep(0.5)

spans = [json.loads(l) for l in open(archivo, encoding="utf-8") if l.strip()]
por_traza = {}
for s in spans:
    por_traza.setdefault(s["context"]["trace_id"], []).append(s)


def arbol(lista):
    hijos = {}
    for s in lista:
        hijos.setdefault(s.get("parent_id"), []).append(s)
    raiz = [s for s in lista if s.get("parent_id") not in {x["context"]["span_id"] for x in lista}]

    def pintar(s, nivel):
        dur = (_t(s["end_time"]) - _t(s["start_time"])) * 1000
        attrs = {k: v for k, v in s["attributes"].items() if k.startswith(("authz.", "auth.", "enduser.", "http.route", "http.response.status_code", "http.status_code"))}
        print("   " * nivel + f"└─ {s['name']}  ({dur:.2f} ms)  {attrs}")
        for h in sorted(hijos.get(s["context"]["span_id"], []), key=lambda x: x["start_time"]):
            pintar(h, nivel + 1)
    for r in raiz:
        pintar(r, 0)


def _t(iso):
    from datetime import datetime
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


get_trazas = [t for t in por_traza.values() if any(s["name"].startswith("GET /recursos/") for s in t)]
for (ruta, status, rid), traza in zip(solicitudes, get_trazas[-2:]):
    print(f"\nSolicitud: GET {ruta} (ana) -> HTTP {status}  X-Request-ID={rid}  trace_id={traza[0]['context']['trace_id']}")
    arbol(traza)
