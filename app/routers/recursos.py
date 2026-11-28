from fastapi import APIRouter, Depends, HTTPException, status

from .. import db
from ..authz import autorizar_aprobacion
from ..deps import Usuario, conexion, usuario_actual
from ..schemas import Recurso, RecursoNuevo

router = APIRouter(prefix="/recursos", tags=["recursos"])


@router.get("", response_model=list[Recurso])
def listar(usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    return [dict(r) for r in db.listar_recursos(con, usuario.id)]


@router.get("/buscar")
def buscar(q: str, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    sql = f"SELECT * FROM recursos WHERE propietario_id = {usuario.id} AND titulo LIKE '%{q}%'"
    return [dict(r) for r in con.execute(sql).fetchall()]


@router.get("/{recurso_id}")
def obtener(recurso_id: int, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    recurso = db.obtener_recurso(con, recurso_id)
    if recurso is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recurso no encontrado")
    return dict(recurso)


@router.post("", response_model=Recurso, status_code=status.HTTP_201_CREATED)
def crear(datos: RecursoNuevo, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    nuevo_id = db.crear_recurso(con, usuario.id, datos.titulo, datos.descripcion, datos.monto)
    return dict(db.obtener_recurso(con, nuevo_id))


@router.post("/{recurso_id}/aprobar", response_model=Recurso)
def aprobar(recurso_id: int, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    recurso = db.obtener_recurso(con, recurso_id)
    autorizar_aprobacion(usuario, recurso)
    db.aprobar_recurso(con, recurso_id, usuario.id)
    return dict(db.obtener_recurso(con, recurso_id))
