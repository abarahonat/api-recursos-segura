# Casos de prueba de las reglas propias (semgrep --test). "ruleid" = debe detectarse; "ok" = no debe.
import jwt
from fastapi import APIRouter, Depends

router = APIRouter()


@router.get("/recursos/{recurso_id}")
def obtener_inseguro(recurso_id: int, usuario=Depends(usuario_actual), con=Depends(conexion)):
    # ruleid: recurso-sin-autorizacion-de-propietario
    recurso = db.obtener_recurso(con, recurso_id)
    return dict(recurso)


@router.get("/recursos/{recurso_id}")
def obtener_seguro(recurso_id: int, usuario=Depends(usuario_actual), con=Depends(conexion)):
    # ok: recurso-sin-autorizacion-de-propietario
    recurso = db.obtener_recurso(con, recurso_id)
    autorizar_lectura(usuario, recurso)
    return dict(recurso)


@router.post("/recursos/{recurso_id}/aprobar")
def aprobar_seguro(recurso_id: int, usuario=Depends(usuario_actual), con=Depends(conexion)):
    with tracer.start_as_current_span("db.obtener_recurso"):
        # ok: recurso-sin-autorizacion-de-propietario
        recurso = db.obtener_recurso(con, recurso_id)
    autorizar_aprobacion(usuario, recurso)
    return dict(recurso)


def buscar_inseguro(con, usuario_id, q):
    # ruleid: sql-construida-dinamicamente
    sql = f"SELECT * FROM recursos WHERE propietario_id = {usuario_id} AND titulo LIKE '%{q}%'"
    # ruleid: sql-construida-dinamicamente
    con.execute("SELECT * FROM recursos WHERE titulo = '" + q + "'")
    return con.execute(sql).fetchall()


def buscar_seguro(con, usuario_id, q):
    # ok: sql-construida-dinamicamente
    return con.execute("SELECT * FROM recursos WHERE propietario_id = ? AND titulo LIKE ?", (usuario_id, q)).fetchall()


def validar_inseguro(token, clave):
    # ruleid: jwt-decode-sin-validacion-estricta
    a = jwt.decode(token, options={"verify_signature": False})
    # ruleid: jwt-decode-sin-validacion-estricta
    b = jwt.decode(token, clave)
    return a, b


def validar_seguro(token, clave):
    # ok: jwt-decode-sin-validacion-estricta
    return jwt.decode(token, clave, algorithms=["HS256"], audience="api-recursos", issuer="https://auth.lab.local")
