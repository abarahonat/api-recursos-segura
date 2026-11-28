"""Autorización centralizada por función (rol) y por objeto (propietario).

Política de denegación por defecto: si ninguna regla concede el acceso, se niega.
Para recursos ajenos se responde 404 para no confirmar su existencia.
"""
from fastapi import HTTPException, status

from .tracing import tracer

NO_ENCONTRADO = HTTPException(status.HTTP_404_NOT_FOUND, "Recurso no encontrado")


def autorizar_lectura(usuario, recurso) -> None:
    with tracer.start_as_current_span("authz.verificar_propietario") as span:
        span.set_attribute("authz.recurso_id", recurso["id"] if recurso else -1)
        permitido = recurso is not None and (recurso["propietario_id"] == usuario.id or usuario.rol == "supervisor")
        span.set_attribute("authz.decision", "permitir" if permitido else "denegar")
        if not permitido:
            raise NO_ENCONTRADO


def exigir_rol(usuario, rol: str) -> None:
    with tracer.start_as_current_span("authz.verificar_rol") as span:
        span.set_attribute("authz.rol_requerido", rol)
        span.set_attribute("authz.decision", "permitir" if usuario.rol == rol else "denegar")
        if usuario.rol != rol:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Operación no permitida para su rol")


def autorizar_aprobacion(usuario, recurso) -> None:
    """Regla de negocio: separación de funciones; nadie aprueba su propia solicitud."""
    exigir_rol(usuario, "supervisor")
    if recurso is None:
        raise NO_ENCONTRADO
    with tracer.start_as_current_span("authz.separacion_funciones") as span:
        propio = recurso["propietario_id"] == usuario.id
        span.set_attribute("authz.decision", "denegar" if propio else "permitir")
        if propio:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No puede aprobar una solicitud propia")
    if recurso["estado"] != "pendiente":
        raise HTTPException(status.HTTP_409_CONFLICT, "La solicitud ya fue aprobada")
