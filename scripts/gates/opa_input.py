"""Construye la entrada JSON de OPA a partir del Dockerfile y de requirements.txt.

Uso: python scripts/gates/opa_input.py Dockerfile requirements.txt > opa-input.json
"""
import json
import re
import sys
from pathlib import Path


def dockerfile(path: str) -> dict:
    lineas = Path(path).read_text(encoding="utf-8").replace("\\\n", " ").splitlines()
    instr = [l.strip() for l in lineas if l.strip() and not l.strip().startswith("#")]
    etapas, actual = [], None
    for l in instr:
        op, _, arg = l.partition(" ")
        op = op.upper()
        if op == "FROM":
            imagen = arg.split()[0]
            actual = {"imagen": imagen, "user": None, "healthcheck": False, "add_remotos": []}
            etapas.append(actual)
        elif actual is not None and op == "USER":
            actual["user"] = arg.strip()
        elif actual is not None and op == "HEALTHCHECK" and not arg.upper().startswith("NONE"):
            actual["healthcheck"] = True
        elif actual is not None and op == "ADD":
            actual["add_remotos"] += [a for a in arg.split() if re.match(r"https?://", a)]
    aliases = {l.split()[-1] for l in instr if l.upper().startswith("FROM ") and " AS " in l.upper()}
    final = etapas[-1]
    salida = {
        "imagenes_base": sorted({e["imagen"] for e in etapas if e["imagen"] not in aliases}),
        "healthcheck": final["healthcheck"],
        "add_remotos": [a for e in etapas for a in e["add_remotos"]],
    }
    if final["user"]:
        salida["usuario_final"] = final["user"]
    return salida


def dependencias(path: str) -> list:
    texto = Path(path).read_text(encoding="utf-8").replace("\\\n", " ")
    deps = []
    for l in texto.splitlines():
        l = l.split("#")[0].strip()
        if not l or l.startswith("-"):
            continue
        nombre = re.split(r"[<>=!~ ;\[]", l, maxsplit=1)[0]
        deps.append({"nombre": nombre, "fijada": bool(re.search(r"==\s*[\w.]+", l)),
                     "hashes": re.findall(r"--hash=(sha256:[0-9a-f]{64})", l)})
    return deps


json.dump({"dockerfile": dockerfile(sys.argv[1]), "dependencias": dependencias(sys.argv[2])},
          sys.stdout, ensure_ascii=False, indent=1)
