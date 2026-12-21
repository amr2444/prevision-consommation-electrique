# Prévision de la consommation électrique d'un bâtiment

Projet du module **Développement d'Applications Intelligentes**.

L'application prévoit la consommation électrique horaire d'un bâtiment pour les prochaines 24 heures, à partir de l'historique de consommation, du calendrier et de la météo.

## Équipe

| Membre | Rôle principal |
|---|---|
| EL BELLAOUI Amr | Données, exploration (notebook), modèle, prédiction, API, CI, décisions d'architecture (ADR), versionnement des données (DVC), fiche du modèle |
| EL Younessi Soulaimane | Interface Streamlit, Docker, tests de comportement, de l'interface et de Docker |
| Benlaama Issam | Tests des données et du modèle (`test_data.py`, `test_train.py`, `test_predict.py`) |
| El Berrani Salaheddine | Tests de l'API (`test_api.py`) et validation de l'installation |

Pour des raisons techniques (machines indisponibles pendant une grande partie du projet), BENLAAMA Issam et EL BERRANI Salaheddine ont été responsables de la partie tests.

## Structure du dépôt

```
prevision-consommation-electrique/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── docs/
│   ├── etude-de-conception.md
│   ├── model_card.md   (fiche du modèle)
│   ├── rapport/        (rapport LaTeX et PDF)
│   └── adr/
├── data/            (jamais dans Git, versionné avec DVC)
├── notebooks/       (exploration uniquement)
├── monprojet/       (package Python)
│   ├── config.py
│   ├── data.py
│   ├── train.py
│   ├── predict.py
│   └── api/
├── ui/              (Streamlit)
├── tests/           (pytest, 51 tests)
├── models/          (produit par l'entraînement, jamais dans Git)
├── deploy/          (image de déploiement en ligne)
├── Dockerfile, docker-compose.yml
└── .github/workflows/ci.yml
```

## Rapport

Le rapport du projet est dans [`docs/rapport/rapport_projet.pdf`](docs/rapport/rapport_projet.pdf) (source LaTeX : `rapport_projet.tex`). La fiche du modèle (données, performances, limites, usage prévu) est dans [`docs/model_card.md`](docs/model_card.md), l'étude de conception dans [`docs/etude-de-conception.md`](docs/etude-de-conception.md).

## Données

Bâtiment **Hog_office_Betsy** (bureaux, ~23 000 m², fuseau US/Central) du jeu de données public
[Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2) :
consommation électrique horaire sur 2016–2017 et température extérieure du site.

## Installation

Python 3.11 à 3.13. Depuis la racine du dépôt (PowerShell) :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si PowerShell refuse d'activer l'environnement : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis relancer l'activation.

## Commandes

Dans l'ordre, environnement activé :

```powershell
python -m monprojet.data            # télécharge les données (≈195 Mo, une seule fois) et crée data/batiment.csv
python -m monprojet.train           # choisit le modèle sur la validation, le mesure sur le test, le sauvegarde s'il bat la baseline de 10 %
python -m monprojet.predict 2017-08-15   # la prévision heure par heure d'un jour, dans le terminal
python -m pytest                    # les 51 tests (n'ont besoin ni des vraies données, ni de l'API, ni de Docker)
ruff check monprojet tests ui       # le style
```

## Les tests

| Fichier | Ce qu'il vérifie |
|---|---|
| `tests/test_data.py` | nettoyage, trous, variables sans fuite du futur, découpage dans l'ordre du temps |
| `tests/test_train.py` | métriques calculées à la main, le modèle bat la baseline de 10 %, choix sur la validation |
| `tests/test_predict.py` | 24 heures par jour, dates refusées, période de test signalée |
| `tests/test_comportement.py` | ce que le modèle a appris : plus le jour que la nuit, moins le samedi, pic aux heures de bureau, même résultat quel que soit l'ordre des colonnes, valeurs plausibles |
| `tests/test_api.py` | codes HTTP : 200, 401, 404, 422, 503 |
| `tests/test_ui.py`, `tests/test_ui_app.py` | la mise en forme des résultats, puis l'interface exécutée par Streamlit (AppTest), avec une fausse API |
| `tests/test_docker.py` | l'image sans secret ni données, pas de root, mêmes versions qu'en développement, compose avec contrôle de santé |
| `tests/test_model_card.py` | la fiche du modèle est complète et dit la même chose que le code |

## L'API

```powershell
copy .env.example .env              # puis choisir une vraie clé dans API_KEY
uvicorn monprojet.api.main:app --reload --env-file .env
```

Documentation interactive : http://localhost:8000/docs

| Route | Rôle |
|---|---|
| `GET /health` | public : modèle chargé ? dates prévisibles ? |
| `POST /v1/prevision` | `{"date": "2017-08-15"}` + en-tête `X-API-Key` → les 24 heures prévues, la consommation réelle et la baseline |

Codes d'erreur : 401 (clé), 422 (date invalide), 404 (date hors des données), 503 (pas de modèle). Voir `docs/adr/003-api-et-securite.md`.

## L'interface

```powershell
python -m streamlit run ui/app.py   # l'API doit tourner ; http://localhost:8501
```

Choisir un jour, saisir la clé, cliquer sur « Prévoir » : la courbe prévue, la consommation réelle et la baseline, le total et le pic du jour, l'erreur du jour face à la baseline (période connue), et un bouton pour télécharger les 24 heures en CSV. Sans clé, le bouton reste grisé ; une mauvaise clé est signalée (401).

## Docker

Sur une machine propre, dans l'ordre :

```powershell
python -m monprojet.data            # data/batiment.csv (≈195 Mo téléchargés une fois)
python -m monprojet.train           # models/modele.joblib et models/metriques.json
copy .env.example .env              # puis changer API_KEY
docker compose up -d --build        # l'API (8000) et l'interface (8501) ; data/ et models/ montés en lecture seule
docker compose ps                   # l'API doit être « healthy » ; l'interface démarre ensuite
docker compose down
```

- L'image ne contient ni les données, ni le modèle, ni la clé : ils arrivent au lancement (`.dockerignore`).
- L'application tourne avec un utilisateur sans droits (`USER app`), pas en root.
- L'API a un contrôle de santé (`/health`) ; l'interface attend qu'elle soit prête (`service_healthy`).

## Déploiement

- `deploy/` contient une image de déploiement en ligne (un seul conteneur, modèle entraîné à la construction) ; voir `deploy/README.md`.
- Les hébergeurs gratuits essayés demandent une carte bancaire (Render) ou font payer Docker (Hugging Face) : pour la démonstration, l'application tourne avec `docker compose up` sur notre PC, et un tunnel Cloudflare lui donne une adresse publique :

```powershell
cloudflared tunnel --url http://localhost:8501   # affiche une adresse https://….trycloudflare.com
```

## Versionner les données avec DVC

```powershell
dvc init
dvc add data/batiment.csv           # crée data/batiment.csv.dvc, versionné par Git
git add data/batiment.csv.dvc data/.gitignore .dvc
git commit -m "Données : Hog_office_Betsy 2016-2017"
mkdir $env:USERPROFILE\dvc-stockage
dvc remote add --local -d stockage $env:USERPROFILE\dvc-stockage
dvc push                            # un coéquipier fera : git pull puis dvc pull
```

## Intégration continue

`.github/workflows/ci.yml` : à chaque push et pull request, `ruff`, `pytest` puis `docker build`. Les tests fabriquent un faux bâtiment : la CI ne télécharge pas les 195 Mo.

## Décisions d'architecture

| ADR | Décision |
|---|---|
| `docs/adr/001-seuil.md` | le modèle doit battre la baseline « J-7 » d'au moins 10 % de MAE |
| `docs/adr/002-validation.md` | découpage chronologique 2016 / S1 2017 / S2 2017, variables d'au moins 24 h |
| `docs/adr/003-api-et-securite.md` | une date en entrée, clé dans `X-API-Key`, codes d'erreur |

## Travaux pratiques

Le dossier [`TP/`](TP/) contient les travaux pratiques du cours, sur l'exemple MaintAI (prédiction de panne) : TP0 (études de conception), TP1 (API FastAPI), TP2 (clé API, CORS), TP3 (Streamlit), TP4 (package), TP5 (MLflow, DVC), TP6 (Docker), TP7 (CI, surveillance, déploiement), TP8 (LLM, recherche par le sens). Chaque TP contient son compte rendu (`COMPTE_RENDU.md`) et ses décisions d'architecture (`docs/adr/`).
