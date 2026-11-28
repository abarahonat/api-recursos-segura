"""Dependencias de FastAPI: configuración, base de datos e identidad del solicitante."""
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import db
from .security import validar_token
from .tracing import tracer

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Usuario:
    id: int
    rol: str


def settings(request: Request):
    return request.app.state.settings


def conexion(request: Request):
    con = db.conectar(request.app.state.settings.db_path)
    try:
        yield con
    finally:
        con.close()


def usuario_actual(cred: HTTPAuthorizationCredentials | None = Depends(_bearer), cfg=Depends(settings)) -> Usuario:
    no_autenticado = HTTPException(status.HTTP_401_UNAUTHORIZED, "Autenticación requerida",
                                   headers={"WWW-Authenticate": "Bearer"})
    with tracer.start_as_current_span("auth.validar_token") as span:
        if cred is None or cred.scheme.lower() != "bearer":
            span.set_attribute("auth.resultado", "sin_token")
            raise no_autenticado
        try:
            claims = validar_token(cfg, cred.credentials)
            usuario = Usuario(id=int(claims["sub"]), rol=str(claims.get("rol", "")))
        except (jwt.InvalidTokenError, ValueError, KeyError) as e:
            span.set_attribute("auth.resultado", "token_invalido")
            span.set_attribute("auth.motivo", type(e).__name__)
            raise no_autenticado
        span.set_attribute("auth.resultado", "valido")
        span.set_attribute("enduser.id", usuario.id)
        span.set_attribute("enduser.role", usuario.rol)
        return usuario
