#!/usr/bin/env bash
# LongTail Sentinel — demo recording run-sheet.
# Start your screen recorder, then run:  bash record-demo.sh
# It performs the exact command sequence from DEMO.md, with pauses sized
# for the narration. Total runtime ≈ 2:30. Terminal font >= 16pt.
set -u
cd "$(dirname "$0")"
pause() { sleep "$1"; }

clear
echo "=================================================="
echo " LongTail Sentinel — Solana monitoring agent"
echo " Long Tail hackathon · AI Agents with CoinGecko Data"
echo "=================================================="
pause 20   # Shot 1 (0:00-0:20): title / README intro

clear
echo "\$ python3 agent.py --once"
python3 agent.py --once
pause 30   # Shot 2 (0:20-0:50): live run on keyless CoinGecko API

clear
echo "\$ cat reports/latest.md   (alerts + watchlist)"
sed -n '1,32p' reports/latest.md
pause 40   # Shot 3 (0:50-1:30): the brief — alert + watchlist table

clear
echo "\$ cat reports/latest.md   (trending pools + provenance)"
sed -n '33,60p' reports/latest.md
pause 30   # Shot 4 (1:30-2:00): pools + provenance

clear
echo "\$ python3 agent.py --watch 900   (autonomous rescan every 15 min)"
timeout 10 python3 agent.py --watch 900 || true
echo
echo "=================================================="
echo " LongTail Sentinel — built from scratch for the"
echo " Long Tail AI Agents track. Data powered by"
echo " CoinGecko API."
echo "=================================================="
pause 20   # Shot 5 (2:00-2:30): watch mode + end card
echo "Done — stop the recorder."
