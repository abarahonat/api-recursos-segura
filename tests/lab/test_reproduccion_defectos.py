"""Reproducción controlada de los defectos D1 y D2 sobre la variante vulnerable aislada
(lab_vulnerable) y retest en condiciones equivalentes sobre la versión corregida.

Estas pruebas documentan el ANTES: pasan porque el defecto existe en la variante vulnerable.
"""
from tests.conftest import token


def test_d1_bola_reproducido_en_variante_vulnerable(client_vulnerable):
    r = client_vulnerable.get("/recursos/3", headers=token(client_vulnerable, "ana"))
    assert r.status_code == 200 and r.json()["propietario_id"] == 2   # ana lee el recurso de bruno


def test_d1_retest_en_version_corregida(client):
    assert client.get("/recursos/3", headers=token(client, "ana")).status_code == 404


def test_d2_sqli_reproducido_en_variante_vulnerable(client_vulnerable):
    r = client_vulnerable.get("/recursos/buscar", params={"q": "x' OR '1'='1' --"}, headers=token(client_vulnerable, "ana"))
    assert r.status_code == 200 and {x["propietario_id"] for x in r.json()} == {1, 2, 3}   # recursos de todos


def test_d2_retest_en_version_corregida(client):
    r = client.get("/recursos/buscar", params={"q": "x' OR '1'='1' --"}, headers=token(client, "ana"))
    assert r.status_code == 200 and r.json() == []
