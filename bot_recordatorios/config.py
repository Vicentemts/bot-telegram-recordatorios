"""Configuración leída desde variables de entorno (o desde un archivo .env)."""

import os
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from dotenv import load_dotenv


class ConfigError(Exception):
    """Falta una variable obligatoria."""


@dataclass(frozen=True)
class Config:
    token: str
    db_path: str
    zona_horaria: ZoneInfo


def cargar_config() -> Config:
    load_dotenv()  # lee el archivo .env si existe
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token or token.startswith("pega_aqui"):
        raise ConfigError(
            "Falta TELEGRAM_BOT_TOKEN. Crea un bot con @BotFather y ponlo en el archivo .env "
            "(mira .env.example)."
        )
    return Config(
        token=token,
        db_path=os.getenv("DB_PATH", "recordatorios.db"),
        zona_horaria=ZoneInfo(os.getenv("ZONA_HORARIA", "America/Santiago")),
    )
