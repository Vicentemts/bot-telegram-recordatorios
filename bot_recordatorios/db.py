"""Almacenamiento en SQLite (módulo `sqlite3` de la biblioteca estándar)."""

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone

ESQUEMA = """
CREATE TABLE IF NOT EXISTS tareas (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    texto   TEXT    NOT NULL,
    hecha   INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS recordatorios (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id   INTEGER NOT NULL,
    texto     TEXT    NOT NULL,
    fecha_utc TEXT    NOT NULL,   -- formato ISO 8601, siempre en UTC
    enviado   INTEGER NOT NULL DEFAULT 0
);
"""


@dataclass(frozen=True)
class Tarea:
    id: int
    chat_id: int
    texto: str
    hecha: bool


@dataclass(frozen=True)
class Recordatorio:
    id: int
    chat_id: int
    texto: str
    fecha: datetime  # con zona horaria UTC


class Repositorio:
    """Todas las consultas filtran por chat_id: cada persona solo ve lo suyo."""

    def __init__(self, ruta: str = "recordatorios.db"):
        self._con = sqlite3.connect(ruta)
        self._con.row_factory = sqlite3.Row
        self._con.executescript(ESQUEMA)

    def cerrar(self) -> None:
        self._con.close()

    # ---------- tareas ----------
    def agregar_tarea(self, chat_id: int, texto: str) -> int:
        with self._con:
            cursor = self._con.execute(
                "INSERT INTO tareas (chat_id, texto) VALUES (?, ?)", (chat_id, texto)
            )
        return cursor.lastrowid

    def listar_tareas(self, chat_id: int) -> list[Tarea]:
        filas = self._con.execute(
            "SELECT * FROM tareas WHERE chat_id = ? ORDER BY hecha, id", (chat_id,)
        ).fetchall()
        return [Tarea(f["id"], f["chat_id"], f["texto"], bool(f["hecha"])) for f in filas]

    def completar_tarea(self, chat_id: int, tarea_id: int) -> bool:
        with self._con:
            cursor = self._con.execute(
                "UPDATE tareas SET hecha = 1 WHERE id = ? AND chat_id = ?", (tarea_id, chat_id)
            )
        return cursor.rowcount > 0

    def borrar_tarea(self, chat_id: int, tarea_id: int) -> bool:
        with self._con:
            cursor = self._con.execute(
                "DELETE FROM tareas WHERE id = ? AND chat_id = ?", (tarea_id, chat_id)
            )
        return cursor.rowcount > 0

    # ---------- recordatorios ----------
    def agregar_recordatorio(self, chat_id: int, texto: str, fecha: datetime) -> int:
        with self._con:
            cursor = self._con.execute(
                "INSERT INTO recordatorios (chat_id, texto, fecha_utc) VALUES (?, ?, ?)",
                (chat_id, texto, fecha.astimezone(timezone.utc).isoformat()),
            )
        return cursor.lastrowid

    def listar_recordatorios(self, chat_id: int) -> list[Recordatorio]:
        filas = self._con.execute(
            "SELECT * FROM recordatorios WHERE chat_id = ? AND enviado = 0 ORDER BY fecha_utc",
            (chat_id,),
        ).fetchall()
        return [self._a_recordatorio(f) for f in filas]

    def borrar_recordatorio(self, chat_id: int, recordatorio_id: int) -> bool:
        with self._con:
            cursor = self._con.execute(
                "DELETE FROM recordatorios WHERE id = ? AND chat_id = ?", (recordatorio_id, chat_id)
            )
        return cursor.rowcount > 0

    def recordatorios_vencidos(self, ahora: datetime) -> list[Recordatorio]:
        filas = self._con.execute(
            "SELECT * FROM recordatorios WHERE enviado = 0 AND fecha_utc <= ? ORDER BY fecha_utc",
            (ahora.astimezone(timezone.utc).isoformat(),),
        ).fetchall()
        return [self._a_recordatorio(f) for f in filas]

    def marcar_enviado(self, recordatorio_id: int) -> None:
        with self._con:
            self._con.execute("UPDATE recordatorios SET enviado = 1 WHERE id = ?", (recordatorio_id,))

    @staticmethod
    def _a_recordatorio(fila: sqlite3.Row) -> Recordatorio:
        return Recordatorio(
            fila["id"], fila["chat_id"], fila["texto"], datetime.fromisoformat(fila["fecha_utc"])
        )
