"""Lista las ejecuciones del pipeline con su commit y el resultado de cada puerta (API pública de GitHub).

Uso: python scripts/ci_ejecuciones.py abarahonat/api-recursos-segura
"""
import json
import sys
import urllib.request

repo = sys.argv[1]


def api(ruta):
    with urllib.request.urlopen(f"https://api.github.com/repos/{repo}/{ruta}") as r:
        return json.load(r)


for run in reversed(api("actions/runs?per_page=20")["workflow_runs"]):
    print(f"Ejecución {run['id']}  commit {run['head_sha'][:7]}  {run['created_at']}  -> {(run['conclusion'] or run['status']).upper()}")
    print(f"  «{run['head_commit']['message'].splitlines()[0][:90]}»")
    for j in sorted(api(f"actions/runs/{run['id']}/jobs")["jobs"], key=lambda j: j["name"]):
        print(f"    {'✓' if j['conclusion'] == 'success' else '✗'} {j['name']:<52} {j['conclusion']}")
    print()
