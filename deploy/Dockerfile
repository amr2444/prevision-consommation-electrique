# Image de déploiement en ligne (Render, offre gratuite) : un seul conteneur, un seul port public.
# Construire depuis la RACINE du dépôt : docker build -f deploy/Dockerfile -t prevision-conso:deploiement .
# Différence avec le Dockerfile de la racine : un hébergeur gratuit n'a pas de volumes, donc
# les données du bâtiment (deploy/batiment.csv, ≈1 Mo) sont copiées et le modèle est
# entraîné pendant la construction.
FROM python:3.11-slim

RUN useradd --create-home --uid 1000 app
WORKDIR /app

COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

COPY --chown=app monprojet ./monprojet
COPY --chown=app ui ./ui
COPY --chown=app deploy/batiment.csv ./data/batiment.csv
COPY --chown=app deploy/start.sh ./start.sh
RUN mkdir -p /app/models && chown app /app/models

ENV DOSSIER_DATA=/app/data \
    DOSSIER_MODELS=/app/models \
    API_URL=http://localhost:8000 \
    PYTHONUNBUFFERED=1

USER app
# Entraînement à la construction (≈40 s). train.py ne sauvegarde le modèle que s'il bat la
# baseline de 10 % : sinon le test échoue et la construction s'arrête.
RUN python -m monprojet.train && test -f /app/models/modele.joblib

EXPOSE 10000
CMD ["sh", "start.sh"]
