# Bot de Telegram: recordatorios y tareas

Bot de **Telegram** hecho en **Python** que sirve como agenda personal: te avisa a la hora que le pidas y guarda tu lista de tareas pendientes. Los datos se guardan en **SQLite**, así que no se pierden si reinicias el bot.

## Ejemplo de conversación

```
Tú:   /recordar 30m sacar la ropa de la lavadora
Bot:  ✅ Listo (#1). Te aviso el 04-12-2026 a las 15:05: sacar la ropa de la lavadora

Tú:   /recordar 18:30 llamar a mi mamá
Bot:  ✅ Listo (#2). Te aviso el 04-12-2026 a las 18:30: llamar a mi mamá

Tú:   /tarea estudiar para el control de Backend II
Bot:  📝 Tarea #1 agregada: estudiar para el control de Backend II

Tú:   /tareas
Bot:  📋 Tus tareas:
      ⬜ #1 estudiar para el control de Backend II

      ... 30 minutos después ...
Bot:  ⏰ Recordatorio: sacar la ropa de la lavadora
```

## Comandos

| Comando | Qué hace |
|---------|----------|
| `/start`, `/ayuda` | Muestra la ayuda |
| `/recordar <cuándo> <texto>` | Crea un recordatorio. `cuándo` puede ser `30m`, `2h`, `1d`, `1h30m` o una hora como `18:30` |
| `/recordatorios` | Lista los recordatorios pendientes |
| `/borrar_recordatorio <id>` | Elimina un recordatorio |
| `/tarea <texto>` | Agrega una tarea |
| `/tareas` | Lista las tareas (⬜ pendiente, ✅ hecha) |
| `/hecho <id>` | Marca una tarea como hecha |
| `/borrar_tarea <id>` | Elimina una tarea |

Cada persona que usa el bot ve **solo sus propios** datos.

## Tecnologías

Python 3.10+ · [python-telegram-bot](https://python-telegram-bot.org) 22 (asyncio + JobQueue) · SQLite (`sqlite3`) · python-dotenv · pytest / pytest-asyncio

## Cómo ejecutarlo

1. **Crea tu bot**: en Telegram habla con [@BotFather](https://t.me/BotFather), usa `/newbot` y copia el token.
2. **Instala**:
   ```bash
   git clone https://github.com/vicentemsduoc/bot-telegram-recordatorios.git
   cd bot-telegram-recordatorios
   python -m venv .venv
   source .venv/bin/activate        # En Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Configura el token** (nunca lo subas a GitHub; `.env` está en `.gitignore`):
   ```bash
   cp .env.example .env
   # edita .env y pega tu TELEGRAM_BOT_TOKEN
   ```
4. **Ejecuta**:
   ```bash
   python -m bot_recordatorios
   ```
   Abre tu bot en Telegram y escribe `/start`.

### Variables de entorno

| Variable | Descripción | Por defecto |
|----------|-------------|-------------|
| `TELEGRAM_BOT_TOKEN` | Token de @BotFather (**obligatorio**) | — |
| `DB_PATH` | Archivo SQLite | `recordatorios.db` |
| `ZONA_HORARIA` | Zona para interpretar horas como `18:30` | `America/Santiago` |

## Tests

Los tests **no necesitan un token real ni internet**: usan una base de datos en memoria y objetos simulados (mocks) en lugar de Telegram.

```bash
pip install -r requirements-dev.txt
pytest
```

## Cómo funciona

```
bot_recordatorios/
├── app.py        # Crea la aplicación, registra los comandos y programa la revisión periódica
├── handlers.py   # Una función por comando (/recordar, /tarea, ...)
├── db.py         # Acceso a SQLite (tablas tareas y recordatorios)
├── tiempo.py     # Convierte "30m" o "18:30" en una fecha concreta
└── config.py     # Lee el token y demás ajustes desde variables de entorno
```

Los recordatorios se guardan en SQLite con su fecha en UTC. Una tarea periódica (cada 30 segundos) busca los que ya vencieron, los envía y los marca como enviados. Como el estado vive en la base de datos y no en memoria, **si el bot se reinicia no se pierde ningún recordatorio**.

## Licencia

[MIT](LICENSE)
