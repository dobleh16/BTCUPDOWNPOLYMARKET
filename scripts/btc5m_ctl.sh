#!/bin/bash
# btc5m_ctl.sh

APP_DIR=$(dirname $(dirname $(realpath $0)))
cd $APP_DIR

case "$1" in
    start)
        echo "Starting bot in dry-run mode..."
        nohup python -m src.main --dry-run > logs/bot.log 2>&1 &
        echo $! > bot.pid
        echo "Bot started with PID $(cat bot.pid)"
        ;;
    start-live)
        echo "Starting bot in LIVE mode..."
        nohup python -m src.main --execute > logs/bot.log 2>&1 &
        echo $! > bot.pid
        echo "Bot started with PID $(cat bot.pid)"
        ;;
    stop)
        if [ -f bot.pid ]; then
            PID=$(cat bot.pid)
            echo "Stopping bot (PID $PID)..."
            kill $PID
            rm bot.pid
            echo "Bot stopped."
        else
            echo "bot.pid not found."
        fi
        ;;
    status)
        if [ -f bot.pid ]; then
            PID=$(cat bot.pid)
            if ps -p $PID > /dev/null; then
                echo "Bot is RUNNING (PID $PID)"
            else
                echo "Bot is CRASHED/STOPPED (PID file exists but process does not)"
            fi
        else
            echo "Bot is STOPPED"
        fi
        ;;
    *)
        echo "Usage: $0 {start|start-live|stop|status}"
        exit 1
esac
