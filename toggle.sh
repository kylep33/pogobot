#!/bin/sh
# match any launch path (relative or absolute) but never the shell running this
pkill -f "^python3 .*pogobot\.py" || exec python3 "$HOME/.local/share/pogobot/pogobot.py"
