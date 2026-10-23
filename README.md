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

## Installation

À compléter (S3).

## Commandes

À compléter au fil des séances.
