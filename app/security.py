"""Contraseñas (Argon2id) y tokens JWT con validación estricta."""
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

_ph = PasswordHasher()
_DUMMY = _ph.hash("valor-ficticio-para-igualar-tiempos")
ALGORITMOS_PERMITIDOS = ["HS256"]  # lista explícita definida en el servidor


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verificar_password(stored: str | None, password: str) -> bool:
    try:
        _ph.verify(stored or _DUMMY, password)
        return stored is not None
    except VerificationError:
        return False


def emitir_token(settings, usuario_id: int, rol: str) -> str:
    ahora = datetime.now(timezone.utc)
    claims = {"sub": str(usuario_id), "rol": rol, "iss": settings.jwt_issuer, "aud": settings.jwt_audience,
              "iat": ahora, "nbf": ahora, "exp": ahora + timedelta(minutes=settings.jwt_minutos)}
    return jwt.encode(claims, settings.jwt_secret, algorithm="HS256")


def validar_token(settings, token: str) -> dict:
    """Rechaza alg=none y cualquier algoritmo fuera de la lista; exige firma, iss, aud, exp y sub."""
    return jwt.decode(token, settings.jwt_secret, algorithms=ALGORITMOS_PERMITIDOS,
                      audience=settings.jwt_audience, issuer=settings.jwt_issuer,
                      options={"require": ["exp", "iat", "iss", "aud", "sub"]})
