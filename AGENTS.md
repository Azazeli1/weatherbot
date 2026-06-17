# AGENTS.md

## Cursor Cloud specific instructions

### What this is
A single-file Telegram weather bot (`weather_bot.py`) built with `aiogram` 3.x. It posts the
current weather for Chișinău (fetched from the public `open-meteo.com` API) to a Telegram
channel on a schedule and responds to `/start`, `/now`, and an inline "refresh" button.

### Running
- Dependencies live in a virtualenv at `.venv` (the startup/update script creates it and installs
  `requirements.txt`). Activate it with `. .venv/bin/activate` or call binaries directly via
  `.venv/bin/python`.
- Run the bot: `.venv/bin/python weather_bot.py` (same as the `worker` process in `Procfile`).
- There is no lint or automated-test setup in this repo. Use `.venv/bin/python -m py_compile weather_bot.py`
  for a basic syntax check.

### Non-obvious caveats
- The bot token and channel id are hardcoded at the top of `weather_bot.py`. The token is also used
  by the live/production deployment.
- Because of the shared token, running the bot here while the production instance is live causes a
  `TelegramConflictError: terminated by other getUpdates request`. This is expected and confirms the
  token authenticates successfully — it is NOT an environment failure. Only one `getUpdates` poller
  per token can run at a time.
- The core weather logic (`get_weather()`) hits `open-meteo.com` directly and can be tested
  standalone without Telegram, e.g.
  `.venv/bin/python -c "import asyncio, weather_bot; print(asyncio.run(weather_bot.get_weather()))"`.
