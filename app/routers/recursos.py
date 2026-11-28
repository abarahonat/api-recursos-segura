from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from .. import db
from ..authz import autorizar_aprobacion, autorizar_lectura
from ..deps import Usuario, conexion, usuario_actual
from ..schemas import Recurso, RecursoNuevo
from ..tracing import tracer

router = APIRouter(prefix="/recursos", tags=["recursos"])


@router.get("", response_model=list[Recurso])
def listar(usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    return [dict(r) for r in db.listar_recursos(con, usuario.id)]


@router.get("/buscar", response_model=list[Recurso])
def buscar(q: Annotated[str, Query(min_length=1, max_length=60)],
           usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    # Consulta parametrizada: q es siempre un literal y el filtro por propietario es fijo.
    return [dict(r) for r in db.buscar_recursos(con, usuario.id, q)]


@router.get("/{recurso_id}", response_model=Recurso)
def obtener(recurso_id: int, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    with tracer.start_as_current_span("db.obtener_recurso"):
        recurso = db.obtener_recurso(con, recurso_id)
    autorizar_lectura(usuario, recurso)  # verificación de propietario antes de responder
    return dict(recurso)


@router.post("", response_model=Recurso, status_code=status.HTTP_201_CREATED)
def crear(datos: RecursoNuevo, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    # El propietario se toma del token, nunca del cuerpo de la solicitud.
    nuevo_id = db.crear_recurso(con, usuario.id, datos.titulo, datos.descripcion, datos.monto)
    return dict(db.obtener_recurso(con, nuevo_id))


@router.post("/{recurso_id}/aprobar", response_model=Recurso)
def aprobar(recurso_id: int, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    with tracer.start_as_current_span("db.obtener_recurso"):
        recurso = db.obtener_recurso(con, recurso_id)
    autorizar_aprobacion(usuario, recurso)
    with tracer.start_as_current_span("db.aprobar_recurso"):
        db.aprobar_recurso(con, recurso_id, usuario.id)
    return dict(db.obtener_recurso(con, recurso_id))
