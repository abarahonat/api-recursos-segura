"""Contratos de entrada y salida. Se rechazan campos no definidos (extra='forbid')."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120,
                                         pattern=r"^[\w\sáéíóúÁÉÍÓÚñÑüÜ.,;:()\-/#'\"]+$")]


class Credenciales(BaseModel):
    model_config = ConfigDict(extra="forbid")
    usuario: Annotated[str, StringConstraints(min_length=3, max_length=32, pattern=r"^[a-z0-9._-]+$")]
    contrasena: Annotated[str, StringConstraints(min_length=8, max_length=128)]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RecursoNuevo(BaseModel):
    model_config = ConfigDict(extra="forbid")  # impide asignar propietario_id o estado desde el cliente
    titulo: Texto
    descripcion: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
    monto: Annotated[Decimal, Field(gt=0, le=100000, max_digits=8, decimal_places=2)]


class Recurso(BaseModel):
    id: int
    titulo: str
    descripcion: str
    monto: Decimal
    estado: str
    # Se omiten intencionalmente propietario_id y aprobado_por: solo se devuelven los campos necesarios.
