package ci.politicas_test

import rego.v1

import data.ci.politicas

permitido := {
	"dockerfile": {
		"imagenes_base": ["python:3.12-slim"], "usuario_final": "10001:10001",
		"healthcheck": true, "add_remotos": [],
	},
	"dependencias": [{"nombre": "fastapi", "fijada": true, "hashes": ["sha256:abc"]}],
}

test_configuracion_segura_es_permitida if {
	count(politicas.deny) == 0 with input as permitido
}

test_contenedor_sin_user_es_denegado if {
	entrada := json.patch(permitido, [{"op": "remove", "path": "/dockerfile/usuario_final"}])
	politicas.deny["D-01 Dockerfile: la etapa final no declara USER (se ejecutaría como root)"] with input as entrada
}

test_user_root_es_denegado if {
	entrada := json.patch(permitido, [{"op": "replace", "path": "/dockerfile/usuario_final", "value": "root"}])
	count(politicas.deny) == 1 with input as entrada
}

test_imagen_latest_es_denegada if {
	entrada := json.patch(permitido, [{"op": "replace", "path": "/dockerfile/imagenes_base", "value": ["python:latest"]}])
	count(politicas.deny) == 1 with input as entrada
}

test_dependencia_sin_hash_es_denegada if {
	entrada := json.patch(permitido, [{"op": "replace", "path": "/dependencias/0/hashes", "value": []}])
	count(politicas.deny) == 1 with input as entrada
}

test_dependencia_sin_version_es_denegada if {
	entrada := json.patch(permitido, [{"op": "replace", "path": "/dependencias/0/fijada", "value": false}])
	count(politicas.deny) == 1 with input as entrada
}

test_etiqueta_sin_digest_solo_advierte if {
	count(politicas.deny) == 0 with input as permitido
	count(politicas.warn) == 1 with input as permitido
}
