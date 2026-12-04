"""Arma la aplicación del bot y la deja corriendo."""

import logging

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from . import handlers
from .config import Config, ConfigError, cargar_config
from .db import Repositorio

logger = logging.getLogger(__name__)

INTERVALO_REVISION_SEGUNDOS = 30


def crear_aplicacion(config: Config, repo: Repositorio | None = None) -> Application:
    app = Application.builder().token(config.token).build()
    app.bot_data["repo"] = repo or Repositorio(config.db_path)
    app.bot_data["zona"] = config.zona_horaria

    comandos = {
        "start": handlers.inicio,
        "ayuda": handlers.inicio,
        "recordar": handlers.recordar,
        "recordatorios": handlers.listar_recordatorios,
        "borrar_recordatorio": handlers.borrar_recordatorio,
        "tarea": handlers.agregar_tarea,
        "tareas": handlers.listar_tareas,
        "hecho": handlers.completar_tarea,
        "borrar_tarea": handlers.borrar_tarea,
    }
    for nombre, funcion in comandos.items():
        app.add_handler(CommandHandler(nombre, funcion))
    app.add_handler(MessageHandler(filters.COMMAND | filters.TEXT, handlers.desconocido))

    # Cada 30 segundos revisa si hay recordatorios que ya deben enviarse.
    app.job_queue.run_repeating(
        handlers.enviar_recordatorios_vencidos, interval=INTERVALO_REVISION_SEGUNDOS, first=5
    )
    return app


def main() -> None:
    logging.basicConfig(format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", level=logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)  # evita mostrar el token en las URLs del log
    try:
        config = cargar_config()
    except ConfigError as error:
        raise SystemExit(f"Error de configuración: {error}")
    logger.info("Bot iniciado. Presiona Ctrl+C para detenerlo.")
    crear_aplicacion(config).run_polling()


if __name__ == "__main__":
    main()
