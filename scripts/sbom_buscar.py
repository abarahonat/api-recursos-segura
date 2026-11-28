"""Localiza un componente en el SBOM CycloneDX y la cadena de dependencias que lo introduce.

Uso: python scripts/sbom_buscar.py evidencias/sbom/sbom.cdx.json starlette
Ante una alerta nueva (p. ej., un CVE en starlette) responde: ¿está en la aplicación?,
¿qué versión?, ¿es directa o transitiva? y ¿qué dependencia directa la arrastra?
"""
import json
import sys

sbom, buscado = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2].lower()
comp = {c["bom-ref"]: c for c in sbom["components"]}
raiz = sbom["metadata"]["component"]["bom-ref"]
grafo = {d["ref"]: d.get("dependsOn", []) for d in sbom["dependencies"]}
directas = set(grafo.get(raiz, []))


def rutas(nodo, objetivo, camino):
    if nodo == objetivo:
        yield camino
    for h in grafo.get(nodo, []):
        if h not in camino:
            yield from rutas(h, objetivo, camino + [h])


encontrados = [r for r, c in comp.items() if c["name"].lower() == buscado]
if not encontrados:
    print(f"{buscado}: no está en el inventario; la alerta no aplica a esta versión.")
for ref in encontrados:
    c = comp[ref]
    print(f"Componente: {c['name']} {c['version']}  purl={c.get('purl')}")
    print(f"Tipo: {'directa' if ref in directas else 'transitiva'}")
    for camino in rutas(raiz, ref, [raiz]):
        print("  Ruta: " + " -> ".join(comp[x]["name"] if x in comp else sbom["metadata"]["component"]["name"] for x in camino))
