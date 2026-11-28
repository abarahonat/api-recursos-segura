"""API de recursos internos (laboratorio). Ejecutar: uvicorn app.main:create_app --factory"""
import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import config, db, tracing
from .routers import auth, recursos

log = logging.getLogger("api")


def create_app(settings=None, router_recursos=None) -> FastAPI:
    settings = settings or config.cargar()
    db.inicializar(settings.db_path)
    app = FastAPI(title="API de recursos internos", version="1.1.0", docs_url=None, redoc_url=None)
    app.state.settings = settings
    tracing.configurar(app, settings.trace_file)

    @app.middleware("http")
    async def cabeceras_seguridad(request: Request, call_next):
        rid = uuid.uuid4().hex[:12]
        try:
            resp = await call_next(request)
        except Exception:  # fallo seguro: sin trazas ni detalles internos hacia el cliente
            log.exception("error_interno request_id=%s", rid)
            resp = JSONResponse({"detail": "Error interno", "request_id": rid}, status_code=500)
        resp.headers["X-Request-ID"] = rid
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        resp.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        return resp

    @app.get("/salud", tags=["operación"])
    def salud():
        return {"estado": "ok"}

    app.include_router(auth.router)
    app.include_router(router_recursos or recursos.router)
    return app

