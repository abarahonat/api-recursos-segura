# syntax=docker/dockerfile:1
# Imagen base: python:3.12-slim (Debian, sin compiladores ni herramientas de desarrollo).
# Se eligió frente a python:3.12 (completa, ~1 GB, cientos de paquetes que la API no usa).
FROM python:3.12-slim AS build
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
COPY requirements.txt .
# Solo versiones fijadas y verificadas por hash (protección de la cadena de suministro).
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --require-hashes --no-deps -r requirements.txt

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH=/opt/venv/bin:$PATH \
    DB_PATH=/data/recursos.db
RUN groupadd --system --gid 10001 api \
 && useradd --system --uid 10001 --gid api --no-create-home --shell /usr/sbin/nologin api \
 && mkdir -p /data && chown api:api /data
COPY --from=build /opt/venv /opt/venv
WORKDIR /srv
COPY --chown=root:root --chmod=0555 app ./app
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/salud').status == 200 else 1)"]
# JWT_SECRET se inyecta en tiempo de ejecución (variable de entorno o secreto del orquestador).
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
