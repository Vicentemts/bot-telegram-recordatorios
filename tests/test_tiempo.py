from datetime import datetime, timedelta, timezone

import pytest

from bot_recordatorios.tiempo import TiempoInvalido, interpretar_cuando
from tests.conftest import AHORA, SANTIAGO


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("30m", timedelta(minutes=30)),
        ("2h", timedelta(hours=2)),
        ("1d", timedelta(days=1)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("2d12h", timedelta(days=2, hours=12)),
    ],
)
def test_duraciones(texto, esperado):
    assert interpretar_cuando(texto, AHORA, SANTIAGO) == AHORA + esperado


def test_hora_del_dia_futura_es_hoy():
    # AHORA = 15:00 UTC = 12:00 en Santiago (UTC-3 en diciembre). 18:30 local sigue siendo hoy.
    resultado = interpretar_cuando("18:30", AHORA, SANTIAGO)
    assert resultado == datetime(2026, 12, 4, 21, 30, tzinfo=timezone.utc)


def test_hora_del_dia_pasada_es_manana():
    resultado = interpretar_cuando("08:00", AHORA, SANTIAGO)
    assert resultado == datetime(2026, 12, 5, 11, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize("texto", ["", "abc", "0m", "25:00", "10x", "18:75"])
def test_formatos_invalidos(texto):
    with pytest.raises(TiempoInvalido):
        interpretar_cuando(texto, AHORA, SANTIAGO)
