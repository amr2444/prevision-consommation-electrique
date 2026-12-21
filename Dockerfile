# Image de l'application : le code et ses bibliothèques, sans les données, le modèle ni le secret.
# Construire : docker build -t prevision-conso:local .
# La même image sert l'API (CMD ci-dessous) et l'interface (commande remplacée dans docker-compose.yml).
FROM python:3.11-slim

WORKDIR /app

# Les bibliothèques d'abord : cette couche reste en cache tant que la liste ne change pas
COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

# Le code ensuite (il change plus souvent)
COPY monprojet ./monprojet
COPY ui ./ui

# Le modèle et les données arrivent au lancement par des volumes (docker-compose.yml)
ENV DOSSIER_DATA=/app/data \
    DOSSIER_MODELS=/app/models \
    PYTHONUNBUFFERED=1

# Sécurité : l'application ne tourne pas en root dans le conteneur
RUN useradd --create-home --uid 1000 app
USER app

EXPOSE 8000 8501
# 0.0.0.0 : écouter toutes les interfaces, sinon l'API est injoignable depuis l'extérieur du conteneur
CMD ["uvicorn", "monprojet.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
