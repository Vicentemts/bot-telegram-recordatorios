from datetime import datetime, timedelta, timezone

from bot_recordatorios import handlers
from tests.conftest import CHAT_ID, respuesta


async def test_start_muestra_la_ayuda(hacer_update, hacer_context):
    update = hacer_update()

    await handlers.inicio(update, hacer_context())

    assert "/recordar" in respuesta(update)
    assert "/tarea" in respuesta(update)


async def test_recordar_guarda_el_recordatorio(hacer_update, hacer_context, repo):
    update = hacer_update()

    await handlers.recordar(update, hacer_context("30m", "sacar", "la", "ropa"))

    pendientes = repo.listar_recordatorios(CHAT_ID)
    assert [r.texto for r in pendientes] == ["sacar la ropa"]
    assert "Listo" in respuesta(update)


async def test_recordar_sin_argumentos_explica_el_uso(hacer_update, hacer_context, repo):
    update = hacer_update()

    await handlers.recordar(update, hacer_context("30m"))

    assert "Uso:" in respuesta(update)
    assert repo.listar_recordatorios(CHAT_ID) == []


async def test_recordar_con_tiempo_invalido_avisa(hacer_update, hacer_context, repo):
    update = hacer_update()

    await handlers.recordar(update, hacer_context("mañana", "algo"))

    assert "No entiendo" in respuesta(update)
    assert repo.listar_recordatorios(CHAT_ID) == []


async def test_flujo_de_tareas(hacer_update, hacer_context):
    update = hacer_update()
    await handlers.agregar_tarea(update, hacer_context("estudiar", "Backend"))
    assert "#1" in respuesta(update)

    await handlers.completar_tarea(update, hacer_context("1"))
    assert "completada" in respuesta(update)

    await handlers.listar_tareas(update, hacer_context())
    assert "✅ #1 estudiar Backend" in respuesta(update)

    await handlers.borrar_tarea(update, hacer_context("1"))
    await handlers.listar_tareas(update, hacer_context())
    assert "No tienes tareas" in respuesta(update)


async def test_hecho_con_id_inexistente_o_invalido(hacer_update, hacer_context):
    update = hacer_update()

    await handlers.completar_tarea(update, hacer_context("99"))
    assert "No encontré" in respuesta(update)

    await handlers.completar_tarea(update, hacer_context("abc"))
    assert "Uso:" in respuesta(update)


async def test_borrar_recordatorio(hacer_update, hacer_context, repo):
    recordatorio_id = repo.agregar_recordatorio(
        CHAT_ID, "algo", datetime.now(timezone.utc) + timedelta(hours=1)
    )
    update = hacer_update()

    await handlers.borrar_recordatorio(update, hacer_context(str(recordatorio_id)))

    assert "eliminado" in respuesta(update)
    assert repo.listar_recordatorios(CHAT_ID) == []


async def test_envia_solo_los_recordatorios_vencidos(hacer_context, repo):
    ahora = datetime.now(timezone.utc)
    repo.agregar_recordatorio(CHAT_ID, "vencido", ahora - timedelta(minutes=1))
    repo.agregar_recordatorio(CHAT_ID, "futuro", ahora + timedelta(hours=1))
    context = hacer_context()

    await handlers.enviar_recordatorios_vencidos(context)

    context.bot.send_message.assert_awaited_once_with(CHAT_ID, "⏰ Recordatorio: vencido")
    assert [r.texto for r in repo.listar_recordatorios(CHAT_ID)] == ["futuro"]


async def test_si_falla_el_envio_el_recordatorio_sigue_pendiente(hacer_context, repo):
    repo.agregar_recordatorio(CHAT_ID, "vencido", datetime.now(timezone.utc) - timedelta(minutes=1))
    context = hacer_context()
    context.bot.send_message.side_effect = RuntimeError("usuario bloqueó el bot")

    await handlers.enviar_recordatorios_vencidos(context)

    assert len(repo.listar_recordatorios(CHAT_ID)) == 1
