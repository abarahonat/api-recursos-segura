"""Persistencia SQLite con datos ficticios. Todas las consultas son parametrizadas."""
import sqlite3
from pathlib import Path

from .security import hash_password

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    usuario TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (rol IN ('empleado', 'supervisor'))
);
CREATE TABLE IF NOT EXISTS recursos (
    id INTEGER PRIMARY KEY,
    propietario_id INTEGER NOT NULL REFERENCES usuarios(id),
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    monto NUMERIC NOT NULL CHECK (monto > 0),
    estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'aprobado')),
    aprobado_por INTEGER REFERENCES usuarios(id)
);
"""

# Identidades ficticias de laboratorio.
USUARIOS = [
    ("ana", "Lab-Ana-2026!", "empleado"),
    ("bruno", "Lab-Bruno-2026!", "empleado"),
    ("carla", "Lab-Carla-2026!", "supervisor"),
]
RECURSOS = [
    (1, "Licencia de software de diseño", "Renovación anual para el área de mercadeo", 1200),
    (1, "Viáticos capacitación", "Taller de seguridad en Antigua Guatemala", 850),
    (2, "Monitor 27 pulgadas", "Reemplazo de equipo dañado", 2300),
    (3, "Servidor de pruebas", "Ampliación del laboratorio interno", 9800),
]


def conectar(path: str) -> sqlite3.Connection:
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def inicializar(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = conectar(path)
    con.executescript(SCHEMA)
    if not con.execute("SELECT 1 FROM usuarios").fetchone():
        con.executemany("INSERT INTO usuarios (usuario, password_hash, rol) VALUES (?, ?, ?)",
                        [(u, hash_password(p), r) for u, p, r in USUARIOS])
        con.executemany("INSERT INTO recursos (propietario_id, titulo, descripcion, monto) VALUES (?, ?, ?, ?)", RECURSOS)
        con.commit()
    con.close()


def obtener_usuario(con, usuario: str):
    return con.execute("SELECT id, usuario, password_hash, rol FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()


def obtener_recurso(con, recurso_id: int):
    return con.execute("SELECT * FROM recursos WHERE id = ?", (recurso_id,)).fetchone()


def listar_recursos(con, propietario_id: int):
    return con.execute("SELECT * FROM recursos WHERE propietario_id = ? ORDER BY id", (propietario_id,)).fetchall()


def buscar_recursos(con, propietario_id: int, termino: str):
    patron = "%" + termino.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    return con.execute(
        "SELECT * FROM recursos WHERE propietario_id = ? AND titulo LIKE ? ESCAPE '\\' ORDER BY id",
        (propietario_id, patron)).fetchall()


def crear_recurso(con, propietario_id: int, titulo: str, descripcion: str, monto) -> int:
    cur = con.execute("INSERT INTO recursos (propietario_id, titulo, descripcion, monto) VALUES (?, ?, ?, ?)",
                      (propietario_id, titulo, descripcion, str(monto)))
    con.commit()
    return cur.lastrowid


def aprobar_recurso(con, recurso_id: int, supervisor_id: int) -> None:
    con.execute("UPDATE recursos SET estado = 'aprobado', aprobado_por = ? WHERE id = ? AND estado = 'pendiente'",
                (supervisor_id, recurso_id))
    con.commit()
