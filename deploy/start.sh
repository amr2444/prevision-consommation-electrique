#!/bin/sh
# L'API écoute seulement à l'intérieur du conteneur (127.0.0.1:8000) ;
# l'interface est la seule porte ouverte sur Internet, sur le port donné par l'hébergeur ($PORT).
# La clé API_KEY vient des variables d'environnement de l'hébergeur, jamais du code.
uvicorn monprojet.api.main:app --host 127.0.0.1 --port 8000 &

# On attend que l'API réponde avant d'ouvrir l'interface (chargement de l'historique)
python - <<'PY'
import time
import urllib.request

for _ in range(60):
    try:
        urllib.request.urlopen("http://localhost:8000/health", timeout=2)
        print("API prête")
        break
    except Exception:
        time.sleep(1)
PY

exec python -m streamlit run ui/app.py \
    --server.address=0.0.0.0 --server.port="${PORT:-10000}" --server.headless=true
