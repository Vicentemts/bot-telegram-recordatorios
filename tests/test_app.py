import pytest

from bot_recordatorios.app import crear_aplicacion
from bot_recordatorios.config import Config, ConfigError, cargar_config
from bot_recordatorios.db import Repositorio
from tests.conftest import SANTIAGO


def test_crear_aplicacion_con_token_falso_registra_los_comandos():
    # El token es falso: construir la aplicación NO se conecta a Telegram.
    config = Config(token="123456:TOKEN-DE-PRUEBA", db_path=":memory:", zona_horaria=SANTIAGO)

    app = crear_aplicacion(config, Repositorio(":memory:"))

    comandos = {c for h in app.handlers[0] if hasattr(h, "commands") for c in h.commands}
    assert {"start", "recordar", "recordatorios", "tarea", "tareas", "hecho"} <= comandos
    assert len(app.job_queue.jobs()) == 1  # la revisión periódica de recordatorios


def test_sin_token_la_configuracion_falla(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setattr("bot_recordatorios.config.load_dotenv", lambda: None)

    with pytest.raises(ConfigError, match="TELEGRAM_BOT_TOKEN"):
        cargar_config()


def test_el_token_se_lee_de_la_variable_de_entorno(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123456:abc")
    monkeypatch.setattr("bot_recordatorios.config.load_dotenv", lambda: None)

    assert cargar_config().token == "123456:abc"
