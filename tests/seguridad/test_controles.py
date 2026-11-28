"""Pruebas automatizadas de los controles de seguridad (versión corregida).

Datos de partida (app/db.py): ana (empleado, id 1) es dueña de los recursos 1 y 2;
bruno (empleado, id 2) del recurso 3; carla (supervisora, id 3) del recurso 4.
"""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from tests.conftest import SECRETO, token


# ---------- P1. Acceso legítimo a un recurso propio ----------
def test_p1_acceso_legitimo_recurso_propio(client):
    """Entrada: ana autenticada solicita GET /recursos/1 (propio). Esperado: 200 con su recurso
    y sin campos internos (propietario_id)."""
    r = client.get("/recursos/1", headers=token(client, "ana"))
    assert r.status_code == 200
    assert r.json()["titulo"] == "Licencia de software de diseño"
    assert "propietario_id" not in r.json()


# ---------- P2. Denegación de acceso a un recurso ajeno (BOLA/IDOR) ----------
@pytest.mark.parametrize("recurso_ajeno", [3, 4])
def test_p2_denegacion_recurso_ajeno(client, recurso_ajeno):
    """Entrada: ana solicita recursos de bruno (3) y de carla (4) cambiando el identificador.
    Esperado: 404 idéntico al de un recurso inexistente, sin datos del recurso."""
    h = token(client, "ana")
    r = client.get(f"/recursos/{recurso_ajeno}", headers=h)
    inexistente = client.get("/recursos/999", headers=h)
    assert r.status_code == 404 and r.json() == inexistente.json() == {"detail": "Recurso no encontrado"}


# ---------- P3. Solicitud sin autenticación válida ----------
def _token(**cambios):
    ahora = datetime.now(timezone.utc)
    claims = {"sub": "1", "rol": "empleado", "iss": "https://auth.lab.local", "aud": "api-recursos",
              "iat": ahora, "exp": ahora + timedelta(minutes=5)}
    clave = cambios.pop("_clave", SECRETO)
    alg = cambios.pop("_alg", "HS256")
    claims.update(cambios)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, clave, algorithm=alg)


@pytest.mark.parametrize("caso, cabecera", [
    ("sin_token", None),
    ("esquema_incorrecto", "Basic YW5hOmxhYg=="),
    ("token_malformado", "Bearer abc.def.ghi"),
    ("firma_con_otra_clave", "Bearer " + _token(_clave="otra-clave-de-32-caracteres-minimo!!")),
    ("alg_none", "Bearer " + jwt.encode({"sub": "1", "rol": "supervisor", "iss": "https://auth.lab.local",
                                         "aud": "api-recursos", "exp": 9999999999, "iat": 1}, None, algorithm="none")),
    ("expirado", "Bearer " + _token(exp=datetime.now(timezone.utc) - timedelta(minutes=1))),
    ("audiencia_incorrecta", "Bearer " + _token(aud="otra-api")),
    ("emisor_incorrecto", "Bearer " + _token(iss="https://atacante.example")),
    ("sin_exp", "Bearer " + _token(exp=None)),
])
def test_p3_solicitud_sin_autenticacion_valida(client, caso, cabecera):
    """Entrada: GET /recursos/1 con cada variante de credencial inválida.
    Esperado: 401 con WWW-Authenticate: Bearer y sin datos."""
    headers = {"Authorization": cabecera} if cabecera else {}
    r = client.get("/recursos/1", headers=headers)
    assert r.status_code == 401, caso
    assert r.headers.get("www-authenticate") == "Bearer"
    assert "titulo" not in r.text


def test_p3b_login_con_credenciales_invalidas_es_generico(client):
    """Entrada: contraseña incorrecta y usuario inexistente. Esperado: mismo 401 y mismo mensaje."""
    a = client.post("/auth/token", json={"usuario": "ana", "contrasena": "incorrecta-123"})
    b = client.post("/auth/token", json={"usuario": "nadie", "contrasena": "incorrecta-123"})
    assert a.status_code == b.status_code == 401 and a.json() == b.json()


# ---------- P4. Validación de entradas inesperadas ----------
@pytest.mark.parametrize("cuerpo, campo", [
    ({"titulo": "Teclado", "descripcion": "Reemplazo", "monto": 100, "propietario_id": 2}, "propietario_id"),
    ({"titulo": "Teclado", "descripcion": "Reemplazo", "monto": 100, "estado": "aprobado"}, "estado"),
    ({"titulo": "Teclado", "descripcion": "Reemplazo", "monto": -5}, "monto"),
    ({"titulo": "Teclado", "descripcion": "Reemplazo", "monto": "1e9"}, "monto"),
    ({"titulo": "<script>alert(1)</script>", "descripcion": "x" * 10, "monto": 10}, "titulo"),
    ({"titulo": "T" * 121, "descripcion": "Reemplazo", "monto": 10}, "titulo"),
    ({"descripcion": "Sin título", "monto": 10}, "titulo"),
])
def test_p4_validacion_de_entrada_inesperada(client, cuerpo, campo):
    """Entrada: POST /recursos con campos no permitidos, tipos o rangos inválidos.
    Esperado: 422 que identifica el campo y ningún recurso nuevo creado."""
    h = token(client, "ana")
    antes = len(client.get("/recursos", headers=h).json())
    r = client.post("/recursos", json=cuerpo, headers=h)
    assert r.status_code == 422
    assert any(campo in map(str, e["loc"]) for e in r.json()["detail"])
    assert len(client.get("/recursos", headers=h).json()) == antes


def test_p4b_creacion_valida_asigna_propietario_del_token(client):
    """Entrada: POST /recursos válido de bruno. Esperado: 201, estado pendiente y visible solo para bruno."""
    r = client.post("/recursos", json={"titulo": "Teclado ergonómico", "descripcion": "Reemplazo", "monto": 350.5},
                    headers=token(client, "bruno"))
    assert r.status_code == 201 and r.json()["estado"] == "pendiente"
    assert client.get(f"/recursos/{r.json()['id']}", headers=token(client, "ana")).status_code == 404


@pytest.mark.parametrize("q", ["x' OR '1'='1' --", "%", "_", "' UNION SELECT * FROM usuarios --"])
def test_p4c_busqueda_con_metacaracteres_no_altera_la_consulta(client, q):
    """Entrada: GET /recursos/buscar con cargas SQL y comodines. Esperado: 200 y lista vacía
    (ana no tiene recursos con ese texto literal); nunca recursos ajenos."""
    r = client.get("/recursos/buscar", params={"q": q}, headers=token(client, "ana"))
    assert r.status_code == 200 and r.json() == []


def test_p4d_busqueda_legitima(client):
    r = client.get("/recursos/buscar", params={"q": "Viáticos"}, headers=token(client, "ana"))
    assert [x["id"] for x in r.json()] == [2]


# ---------- P5. Restricción por rol y regla de negocio ----------
def test_p5_empleado_no_puede_aprobar(client):
    """Entrada: bruno (empleado) aprueba el recurso 1. Esperado: 403 y el recurso sigue pendiente."""
    r = client.post("/recursos/1/aprobar", headers=token(client, "bruno"))
    assert r.status_code == 403
    assert client.get("/recursos/1", headers=token(client, "ana")).json()["estado"] == "pendiente"


def test_p5b_supervisor_no_aprueba_su_propia_solicitud(client):
    """Regla de separación de funciones. Entrada: carla aprueba el recurso 4 (propio). Esperado: 403."""
    r = client.post("/recursos/4/aprobar", headers=token(client, "carla"))
    assert r.status_code == 403 and "propia" in r.json()["detail"]


def test_p5c_supervisor_aprueba_solicitud_ajena_una_sola_vez(client):
    """Entrada: carla aprueba el recurso 3 dos veces. Esperado: 200 'aprobado' y luego 409."""
    h = token(client, "carla")
    assert client.post("/recursos/3/aprobar", headers=h).json()["estado"] == "aprobado"
    assert client.post("/recursos/3/aprobar", headers=h).status_code == 409


def test_p5d_supervisor_puede_consultar_para_aprobar(client):
    assert client.get("/recursos/1", headers=token(client, "carla")).status_code == 200


# ---------- Controles transversales ----------
def test_cabeceras_de_seguridad(client):
    h = client.get("/salud").headers
    assert h["x-content-type-options"] == "nosniff" and h["cache-control"] == "no-store"
    assert "default-src 'none'" in h["content-security-policy"] and h["x-request-id"]


def test_configuracion_sin_secreto_no_arranca(monkeypatch):
    from app.config import ConfiguracionInvalida, cargar
    monkeypatch.setenv("JWT_SECRET", "corto")
    with pytest.raises(ConfiguracionInvalida):
        cargar()
