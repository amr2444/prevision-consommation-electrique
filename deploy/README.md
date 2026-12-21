# Déploiement en ligne

L'application tourne sur **Render** (offre gratuite) à partir de ce dossier.

| Fichier | Rôle |
|---|---|
| `Dockerfile` | image de déploiement : copie `batiment.csv`, entraîne le modèle à la construction, lance l'API et l'interface |
| `start.sh` | démarre l'API en interne (127.0.0.1:8000), attend qu'elle réponde, puis ouvre l'interface sur `$PORT` |
| `batiment.csv` | les 17 544 heures préparées par `python -m monprojet.data` (≈1 Mo) : un hébergeur gratuit n'a ni volume ni accès à notre stockage DVC local |

Réglages du service Render : *Language* Docker, *Dockerfile Path* `deploy/Dockerfile`, *Docker Build Context Directory* `.` (la racine), *Instance Type* Free, variable d'environnement `API_KEY` (la clé de démonstration, transmise à part, jamais dans Git).

Limites de l'offre gratuite : le service s'endort après 15 minutes sans visite ; la première ouverture suivante prend environ une minute. 512 Mo de mémoire pour l'API et l'interface.
