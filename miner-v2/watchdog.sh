#!/bin/bash
# Keeps miner + srv.us tunnel alive. Tunnel URL is derived from serveo_key,
# so it is stable across reconnects: https://vqlivuq2gpmjhjiywd3vhp32y4.srv.us
cd "$(dirname "$0")"
while true; do
  curl -s --max-time 5 http://127.0.0.1:8921/health >/dev/null 2>&1 || {
    PORT=8921 nohup python3 miner.py >> miner.log 2>&1 &
    echo $! > miner.pid; sleep 2; }
  if ! pgrep -f "srv.us" >/dev/null; then
    nohup ssh -i serveo_key -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      -o "ProxyCommand=python3 $PWD/connect.py %h %p" -o ServerAliveInterval=30 \
      -o ExitOnForwardFailure=yes -R 1:127.0.0.1:8921 srv.us >> srvus.log 2>&1 &
    echo $! > srvus.pid
  fi
  sleep 30
done
