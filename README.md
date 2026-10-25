# Prévision de la consommation électrique d'un bâtiment

Projet du module **Développement d'Applications Intelligentes**.

L'application prévoit la consommation électrique horaire d'un bâtiment pour les prochaines 24 heures, à partir de l'historique de consommation, du calendrier et de la météo.

## Équipe

| Membre | Rôle principal |
|---|---|
| El Bellaloui Amr | Données, modèle, prédiction, API, CI |
| Benlaama Issam | Exploration des données (notebooks), décisions d'architecture (ADR) |
| EL Younessi Soulaimane | Interface Streamlit, Docker |
| El Berrani Salaheddine | Tests (pytest), versionnement des données (DVC) |

## Structure du dépôt

```
prevision-consommation-electrique/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── docs/
│   ├── etude-de-conception.md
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
├── tests/           (pytest)
├── models/          (produit par l'entraînement, jamais dans Git)
├── Dockerfile, docker-compose.yml
└── .github/workflows/ci.yml
```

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

Dans l'ordre :

```powershell
python -m monprojet.data     # télécharge les données (≈195 Mo, une seule fois) et crée data/batiment.csv
python -m monprojet.train    # entraîne, évalue, sauvegarde models/modele.joblib et models/metriques.json
```
