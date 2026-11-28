# Políticas de configuración y dependencias evaluadas en el pipeline (OPA, Rego v1).
# Entrada: JSON generado por scripts/gates/opa_input.py a partir del Dockerfile y requirements.txt.
package ci.politicas

import rego.v1

# ---------- Reglas que BLOQUEAN (deny) ----------

# D-01: el contenedor final no debe ejecutarse como root.
deny contains msg if {
	not input.dockerfile.usuario_final
	msg := "D-01 Dockerfile: la etapa final no declara USER (se ejecutaría como root)"
}

deny contains msg if {
	input.dockerfile.usuario_final in {"root", "0", "0:0", "root:root"}
	msg := sprintf("D-01 Dockerfile: USER %v ejecuta el contenedor como root", [input.dockerfile.usuario_final])
}

# D-02: no se permite la etiqueta latest ni imágenes sin etiqueta.
deny contains msg if {
	some imagen in input.dockerfile.imagenes_base
	not contains(imagen, "@sha256:")
	_etiqueta_flotante(imagen)
	msg := sprintf("D-02 Dockerfile: imagen base %v sin versión fija (latest o sin etiqueta)", [imagen])
}

# D-03: toda dependencia debe estar fijada con == y con hash (pip --require-hashes).
deny contains msg if {
	some dep in input.dependencias
	not dep.fijada
	msg := sprintf("D-03 Dependencias: %v no está fijada con una versión exacta (==)", [dep.nombre])
}

deny contains msg if {
	some dep in input.dependencias
	count(dep.hashes) == 0
	msg := sprintf("D-03 Dependencias: %v no tiene hash de integridad", [dep.nombre])
}

# D-04: no se permite ADD con URL remota (descarga sin verificación).
deny contains msg if {
	some origen in input.dockerfile.add_remotos
	msg := sprintf("D-04 Dockerfile: ADD descarga %v sin verificación de integridad", [origen])
}

# ---------- Reglas que solo ADVIERTEN (warn) ----------

warn contains msg if {
	some imagen in input.dockerfile.imagenes_base
	not contains(imagen, "@sha256:")
	not _etiqueta_flotante(imagen)
	msg := sprintf("W-01 Dockerfile: %v usa etiqueta y no digest; fijar por @sha256 para builds reproducibles", [imagen])
}

warn contains msg if {
	not input.dockerfile.healthcheck
	msg := "W-02 Dockerfile: sin HEALTHCHECK"
}

_etiqueta_flotante(imagen) if not contains(imagen, ":")

_etiqueta_flotante(imagen) if endswith(imagen, ":latest")
