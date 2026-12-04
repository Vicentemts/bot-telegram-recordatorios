"""Comandos del bot. Cada función recibe (update, context) como pide python-telegram-bot."""

import logging
from datetime import datetime, timezone

from telegram import Update
from telegram.ext import ContextTypes

from .db import Repositorio
from .tiempo import TiempoInvalido, interpretar_cuando

logger = logging.getLogger(__name__)

AYUDA = (
    "👋 ¡Hola! Soy tu bot de recordatorios y tareas.\n\n"
    "⏰ Recordatorios\n"
    "/recordar <cuándo> <texto> – ej: /recordar 30m sacar la ropa\n"
    "    cuándo: 30m, 2h, 1d, 1h30m o una hora como 18:30\n"
    "/recordatorios – lista los pendientes\n"
    "/borrar_recordatorio <id> – elimina uno\n\n"
    "✅ Tareas\n"
    "/tarea <texto> – agrega una tarea\n"
    "/tareas – lista tus tareas\n"
    "/hecho <id> – marca una tarea como hecha\n"
    "/borrar_tarea <id> – elimina una tarea"
)


def _repo(context: ContextTypes.DEFAULT_TYPE) -> Repositorio:
    return context.application.bot_data["repo"]


def _parsear_id(args: list[str]) -> int | None:
    """Devuelve el primer argumento como número, o None si falta o no es un número."""
    return int(args[0]) if args and args[0].isdigit() else None


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(AYUDA)


async def recordar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /recordar <cuándo> <texto>\nEjemplo: /recordar 30m sacar la ropa")
        return
    zona = context.application.bot_data["zona"]
    try:
        fecha = interpretar_cuando(context.args[0], datetime.now(timezone.utc), zona)
    except TiempoInvalido as error:
        await update.message.reply_text(f"⚠️ {error}")
        return
    texto = " ".join(context.args[1:])
    recordatorio_id = _repo(context).agregar_recordatorio(update.effective_chat.id, texto, fecha)
    await update.message.reply_text(
        f"✅ Listo (#{recordatorio_id}). Te aviso el {fecha.astimezone(zona):%d-%m-%Y a las %H:%M}: {texto}"
    )


async def listar_recordatorios(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    zona = context.application.bot_data["zona"]
    pendientes = _repo(context).listar_recordatorios(update.effective_chat.id)
    if not pendientes:
        await update.message.reply_text("No tienes recordatorios pendientes 🎉")
        return
    lineas = [f"#{r.id} – {r.fecha.astimezone(zona):%d-%m %H:%M} – {r.texto}" for r in pendientes]
    await update.message.reply_text("⏰ Recordatorios pendientes:\n" + "\n".join(lineas))


async def borrar_recordatorio(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    recordatorio_id = _parsear_id(context.args)
    if recordatorio_id is None:
        await update.message.reply_text("Uso: /borrar_recordatorio <id>")
        return
    if _repo(context).borrar_recordatorio(update.effective_chat.id, recordatorio_id):
        await update.message.reply_text(f"🗑️ Recordatorio #{recordatorio_id} eliminado.")
    else:
        await update.message.reply_text(f"No encontré el recordatorio #{recordatorio_id}.")


async def agregar_tarea(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    texto = " ".join(context.args).strip()
    if not texto:
        await update.message.reply_text("Uso: /tarea <texto>\nEjemplo: /tarea estudiar para el examen")
        return
    tarea_id = _repo(context).agregar_tarea(update.effective_chat.id, texto)
    await update.message.reply_text(f"📝 Tarea #{tarea_id} agregada: {texto}")


async def listar_tareas(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tareas = _repo(context).listar_tareas(update.effective_chat.id)
    if not tareas:
        await update.message.reply_text("No tienes tareas. Agrega una con /tarea <texto>")
        return
    lineas = [f"{'✅' if t.hecha else '⬜'} #{t.id} {t.texto}" for t in tareas]
    await update.message.reply_text("📋 Tus tareas:\n" + "\n".join(lineas))


async def completar_tarea(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tarea_id = _parsear_id(context.args)
    if tarea_id is None:
        await update.message.reply_text("Uso: /hecho <id>")
        return
    if _repo(context).completar_tarea(update.effective_chat.id, tarea_id):
        await update.message.reply_text(f"🎉 Tarea #{tarea_id} completada.")
    else:
        await update.message.reply_text(f"No encontré la tarea #{tarea_id}.")


async def borrar_tarea(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tarea_id = _parsear_id(context.args)
    if tarea_id is None:
        await update.message.reply_text("Uso: /borrar_tarea <id>")
        return
    if _repo(context).borrar_tarea(update.effective_chat.id, tarea_id):
        await update.message.reply_text(f"🗑️ Tarea #{tarea_id} eliminada.")
    else:
        await update.message.reply_text(f"No encontré la tarea #{tarea_id}.")


async def enviar_recordatorios_vencidos(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Tarea periódica: busca recordatorios cuya hora ya llegó y los envía."""
    repo: Repositorio = context.application.bot_data["repo"]
    for recordatorio in repo.recordatorios_vencidos(datetime.now(timezone.utc)):
        try:
            await context.bot.send_message(recordatorio.chat_id, f"⏰ Recordatorio: {recordatorio.texto}")
        except Exception:
            # Si falla (p. ej. el usuario bloqueó el bot) lo dejamos pendiente y seguimos con el resto.
            logger.exception("No se pudo enviar el recordatorio #%s", recordatorio.id)
            continue
        repo.marcar_enviado(recordatorio.id)
        logger.info("Recordatorio #%s enviado", recordatorio.id)


async def desconocido(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("No entendí 🤔 Escribe /ayuda para ver los comandos.")
