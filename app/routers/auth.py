from fastapi import APIRouter, Depends, HTTPException, status

from .. import db
from ..deps import conexion, settings
from ..schemas import Credenciales, Token
from ..security import emitir_token, verificar_password

router = APIRouter(prefix="/auth", tags=["autenticación"])


@router.post("/token", response_model=Token)
def token(datos: Credenciales, con=Depends(conexion), cfg=Depends(settings)):
    u = db.obtener_usuario(con, datos.usuario)
    if not verificar_password(u["password_hash"] if u else None, datos.contrasena):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciales inválidas")  # mensaje genérico
    return Token(access_token=emitir_token(cfg, u["id"], u["rol"]), expires_in=cfg.jwt_minutos * 60)
