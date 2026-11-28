"""App de la variante vulnerable. Ejecutar SOLO en 127.0.0.1 y con datos ficticios."""
from app.main import create_app as _create
from lab_vulnerable.router_vulnerable import router


def create_app():
    return _create(router_recursos=router)
