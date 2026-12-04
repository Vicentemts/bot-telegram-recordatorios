from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from zoneinfo import ZoneInfo

import pytest

from bot_recordatorios.db import Repositorio

SANTIAGO = ZoneInfo("America/Santiago")
CHAT_ID = 111


@pytest.fixture
def repo():
    repositorio = Repositorio(":memory:")  # base de datos temporal, solo en memoria
    yield repositorio
    repositorio.cerrar()


@pytest.fixture
def hacer_update():
    """Crea un Update falso: solo necesitamos message.reply_text y effective_chat.id."""

    def _crear(chat_id: int = CHAT_ID):
        return SimpleNamespace(
            message=SimpleNamespace(reply_text=AsyncMock()),
            effective_chat=SimpleNamespace(id=chat_id),
        )

    return _crear


@pytest.fixture
def hacer_context(repo):
    """Crea un Context falso con los argumentos del comando, la base de datos y el bot."""

    def _crear(*args: str):
        aplicacion = SimpleNamespace(bot_data={"repo": repo, "zona": SANTIAGO})
        return SimpleNamespace(args=list(args), application=aplicacion, bot=SimpleNamespace(send_message=AsyncMock()))

    return _crear


def respuesta(update) -> str:
    """Texto que el bot respondió."""
    return update.message.reply_text.call_args.args[0]


AHORA = datetime(2026, 12, 4, 15, 0, tzinfo=timezone.utc)
