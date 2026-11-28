import secrets
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402

SECRETO = secrets.token_urlsafe(48)  # efímero: solo existe durante la ejecución de las pruebas


def _settings(tmp_path):
    return Settings(jwt_secret=SECRETO, jwt_issuer="https://auth.lab.local", jwt_audience="api-recursos",
                    jwt_minutos=15, db_path=str(tmp_path / "test.db"), trace_file=None)


@pytest.fixture()
def cfg(tmp_path):
    return _settings(tmp_path)


@pytest.fixture()
def client(cfg):
    return TestClient(create_app(cfg))


@pytest.fixture()
def client_vulnerable(tmp_path):
    from lab_vulnerable.router_vulnerable import router
    (tmp_path / "vuln").mkdir()
    return TestClient(create_app(_settings(tmp_path / "vuln"), router))


CREDENCIALES = {"ana": "Lab-Ana-2026!", "bruno": "Lab-Bruno-2026!", "carla": "Lab-Carla-2026!"}


def token(client, usuario):
    r = client.post("/auth/token", json={"usuario": usuario, "contrasena": CREDENCIALES[usuario]})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
