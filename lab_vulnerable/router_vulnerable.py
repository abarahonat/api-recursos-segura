"""VERSIÓN VULNERABLE (1.0.0) de los endpoints de recursos. Solo para el laboratorio."""
from fastapi import APIRouter, Depends, HTTPException

from app import db
from app.deps import Usuario, conexion, usuario_actual
from app.routers.recursos import aprobar, crear, listar

router = APIRouter(prefix="/recursos", tags=["recursos (VULNERABLE)"])
router.add_api_route("", listar, methods=["GET"])
router.add_api_route("", crear, methods=["POST"], status_code=201)


@router.get("/buscar")
def buscar(q: str, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    # D2 (CWE-89): el término se concatena dentro de la sentencia SQL.
    sql = f"SELECT * FROM recursos WHERE propietario_id = {usuario.id} AND titulo LIKE '%{q}%'"
    return [dict(r) for r in con.execute(sql).fetchall()]


@router.get("/{recurso_id}")
def obtener(recurso_id: int, usuario: Usuario = Depends(usuario_actual), con=Depends(conexion)):
    # D1 (CWE-639): se consulta por identificador sin verificar el propietario.
    recurso = db.obtener_recurso(con, recurso_id)
    if recurso is None:
        raise HTTPException(404, "Recurso no encontrado")
    return dict(recurso)


router.add_api_route("/{recurso_id}/aprobar", aprobar, methods=["POST"])
