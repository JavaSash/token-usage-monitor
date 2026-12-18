# Token Usage Monitor

Python 3.11+; authenticated Codex CLI on each Windows laptop. No external Python dependencies.

## Start

Set user environment variables TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID and MONITOR_DB (absolute path to portable SQLite file). Optional MONITOR_INTERVAL defaults to 300 seconds. Run `run.cmd` from CMD. Create a Telegram bot via BotFather and send it a message before starting. Never commit credentials.

For autostart create a Windows Task Scheduler task at logon under your own account, action run.cmd, and select Do not start a new instance. Stop the task before switching laptops.

## Two laptops

Use the same bot and account on both devices. Stop the monitor on A, wait for the database to finish syncing or copy the closed database to B, then start B. Do not run simultaneously. Do not put live SQLite on a network filesystem; use local copies and sync only when closed. Keep backups. The database preserves thresholds, command offset and history. Configure secrets separately on each laptop.

Commands: /status, /history, /help. Run tests: python -m unittest discover.

Forecast is based on quota percentages, not token counts. Delivery is at-least-once (a crash after Telegram accepts a message may duplicate it). First observation establishes a baseline. No historical notifications are generated for already crossed thresholds.
