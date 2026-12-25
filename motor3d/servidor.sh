curl -s -o /dev/null http://127.0.0.1:8126/monta.sh || { setsid nohup python3 -m http.server 8126 --bind 127.0.0.1 >/dev/null 2>&1 & sleep 1; }
