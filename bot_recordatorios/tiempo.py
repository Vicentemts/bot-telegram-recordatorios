"""Interpreta cuándo quiere el usuario que le recordemos algo."""

import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# Duraciones: 30m, 2h, 1d, 1h30m, 2d12h ...
_DURACION = re.compile(r"^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?$", re.IGNORECASE)
# Hora del día: 18:30 o 9:05
_HORA = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")


class TiempoInvalido(ValueError):
    pass


def interpretar_cuando(texto: str, ahora: datetime, zona: ZoneInfo) -> datetime:
    """Devuelve la fecha (en UTC) a la que hay que avisar.

    Formatos válidos:
      * duración desde ahora: ``30m``, ``2h``, ``1d``, ``1h30m``
      * hora del día: ``18:30`` (hoy si aún no pasa; si ya pasó, mañana)
    """
    texto = texto.strip()
    ahora = ahora.astimezone(timezone.utc)

    coincide_hora = _HORA.match(texto)
    if coincide_hora:
        hora, minuto = int(coincide_hora.group(1)), int(coincide_hora.group(2))
        local = ahora.astimezone(zona).replace(hour=hora, minute=minuto, second=0, microsecond=0)
        if local <= ahora.astimezone(zona):
            local += timedelta(days=1)
        return local.astimezone(timezone.utc)

    coincide_duracion = _DURACION.match(texto)
    if texto and coincide_duracion:
        dias, horas, minutos = (int(g) if g else 0 for g in coincide_duracion.groups())
        duracion = timedelta(days=dias, hours=horas, minutes=minutos)
        if duracion > timedelta(0):
            return ahora + duracion

    raise TiempoInvalido(f"No entiendo «{texto}». Usa por ejemplo 30m, 2h, 1d o una hora como 18:30.")
