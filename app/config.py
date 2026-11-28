"""Configuración leída del entorno. Los secretos nunca se escriben en el código."""
import os
from dataclasses import dataclass
from pathlib import Path


class ConfiguracionInvalida(RuntimeError):
    pass


@dataclass(frozen=True)
class Settings:
    jwt_secret: str
    jwt_issuer: str
    jwt_audience: str
    jwt_minutos: int
    db_path: str
    trace_file: str | None


def cargar() -> Settings:
    secret = os.environ.get("JWT_SECRET", "")
    if len(secret) < 32:
        # Fallo seguro: sin un secreto de al menos 256 bits la API no arranca.
        raise ConfiguracionInvalida("JWT_SECRET no configurado o con menos de 32 caracteres")
    return Settings(
        jwt_secret=secret,
        jwt_issuer=os.environ.get("JWT_ISSUER", "https://auth.lab.local"),
        jwt_audience=os.environ.get("JWT_AUDIENCE", "api-recursos"),
        jwt_minutos=int(os.environ.get("JWT_MINUTOS", "15")),
        db_path=os.environ.get("DB_PATH", str(Path(__file__).resolve().parent.parent / "data" / "recursos.db")),
        trace_file=os.environ.get("TRACE_FILE"),
    )
