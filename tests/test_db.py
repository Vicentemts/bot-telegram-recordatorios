from datetime import datetime, timedelta, timezone

from tests.conftest import AHORA


def test_tareas_se_guardan_y_se_completan(repo):
    tarea_id = repo.agregar_tarea(1, "Estudiar")

    assert [t.texto for t in repo.listar_tareas(1)] == ["Estudiar"]
    assert repo.completar_tarea(1, tarea_id) is True
    assert repo.listar_tareas(1)[0].hecha is True


def test_cada_chat_solo_ve_y_modifica_lo_suyo(repo):
    tarea_id = repo.agregar_tarea(1, "Privada")

    assert repo.listar_tareas(2) == []
    assert repo.completar_tarea(2, tarea_id) is False
    assert repo.borrar_tarea(2, tarea_id) is False
    assert len(repo.listar_tareas(1)) == 1


def test_recordatorios_vencidos_solo_devuelve_los_que_ya_llegaron(repo):
    repo.agregar_recordatorio(1, "ya pasó", AHORA - timedelta(minutes=5))
    repo.agregar_recordatorio(1, "falta", AHORA + timedelta(hours=1))

    vencidos = repo.recordatorios_vencidos(AHORA)

    assert [r.texto for r in vencidos] == ["ya pasó"]
    assert vencidos[0].fecha.tzinfo is not None


def test_recordatorio_enviado_ya_no_aparece(repo):
    recordatorio_id = repo.agregar_recordatorio(1, "algo", AHORA - timedelta(minutes=1))

    repo.marcar_enviado(recordatorio_id)

    assert repo.recordatorios_vencidos(AHORA) == []
    assert repo.listar_recordatorios(1) == []


def test_los_datos_persisten_en_un_archivo(tmp_path):
    from bot_recordatorios.db import Repositorio

    ruta = str(tmp_path / "datos.db")
    primero = Repositorio(ruta)
    primero.agregar_tarea(1, "Sobrevive al reinicio")
    primero.cerrar()

    segundo = Repositorio(ruta)
    assert [t.texto for t in segundo.listar_tareas(1)] == ["Sobrevive al reinicio"]
    segundo.cerrar()
