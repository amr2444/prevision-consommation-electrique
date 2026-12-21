# Étude de conception

**Projet :** Prévision de la consommation électrique d'un bâtiment
**Équipe :** EL BELLAOUI Amr, Benlaama Issam, EL Younessi Soulaimane, El Berrani Salaheddine

---

## 1. Problème

La consommation électrique d'un bâtiment (bureaux, campus, établissement public) varie fortement selon l'heure, le jour de la semaine, la saison, les jours fériés et la météo. Sans prévision, le gestionnaire subit les pics de consommation : dépassement de puissance souscrite, coûts plus élevés, difficulté à planifier le chauffage ou la climatisation.

**Objectif :** prévoir la consommation électrique horaire (en kWh) du bâtiment pour les **24 prochaines heures**.

Il s'agit d'un problème de **régression sur série temporelle**.

## 2. Utilisateurs et usage

| Utilisateur | Besoin | Usage de l'application |
|---|---|---|
| Gestionnaire du bâtiment | Anticiper les pics | Consulte la courbe prévue pour le lendemain |
| Responsable énergie | Réduire la facture | Compare prévision et consommation réelle |
| Autre logiciel (GTB, tableau de bord) | Intégrer la prévision | Appelle l'API |

**Scénario principal :** chaque soir, l'utilisateur ouvre l'interface, choisit une date, et obtient la courbe de consommation prévue heure par heure pour le lendemain, avec la consommation des jours précédents pour comparaison.

## 3. Données

**Source envisagée :** Proposition : un bâtiment du jeu de données public **Building Data Genome Project 2** (relevés horaires de compteurs électriques de bâtiments réels, avec données météo associées).

| Variable | Type | Rôle |
|---|---|---|
| `timestamp` | date-heure (pas horaire) | index temporel |
| `consommation_kwh` | numérique | **cible** |
| `temperature` | numérique (°C) | explicative (météo) |
| `humidite`, autres météo | numérique | explicatives (optionnel) |

**Variables construites (features) :**
- calendrier : heure, jour de la semaine, mois, week-end, jour férié ;
- historique (lags) : consommation à H-24 et H-168 (même heure la veille et la semaine précédente) ;
- moyennes glissantes sur 24 h et 7 jours.

**Prétraitement :** vérification du pas horaire, traitement des valeurs manquantes (interpolation sur trous courts, suppression des périodes longues), détection des valeurs aberrantes (compteur à zéro, pics impossibles).

**Règle :** les données ne sont jamais dans Git, elles sont versionnées avec DVC (S7).

## 4. Approche

1. **Baseline naïve** : la consommation prévue = la consommation à la même heure, 7 jours avant. Tout modèle doit faire mieux.
2. **Régression linéaire** sur les features : modèle simple et interprétable.
3. **Modèle à base d'arbres** (Random Forest ou Gradient Boosting, scikit-learn) : capte les effets non linéaires (température / chauffage-climatisation, interactions heure × jour).

Le meilleur modèle selon la validation est sauvegardé dans `models/`.

## 5. Validation et métriques

**Validation temporelle obligatoire :** les données sont découpées dans l'ordre du temps (pas de mélange aléatoire), pour ne jamais entraîner sur le futur. Découpage prévu : entraînement sur le passé, validation sur la période suivante, test sur la période la plus récente, plus une validation croisée temporelle (`TimeSeriesSplit`). Détail dans `docs/adr/002-validation.md`.

**Métriques :**
- **MAE** (erreur absolue moyenne, en kWh) : métrique principale, facile à expliquer ;
- **RMSE** : pénalise davantage les grosses erreurs, donc les pics ratés ;
- **MAPE** (%) : erreur relative, comparable entre bâtiments.

**Critère d'acceptation (seuil) :** le modèle est retenu s'il réduit la MAE d'au moins **10 %** par rapport à la baseline naïve sur le jeu de test. Justification dans `docs/adr/001-seuil.md`.

## 6. Architecture

```
données (data/)  →  monprojet/data.py   →  monprojet/train.py  →  models/modele.joblib
                                                                        │
                    ui/ (Streamlit)  →  monprojet/api/ (FastAPI)  →  monprojet/predict.py
```

| Composant | Rôle | Séance |
|---|---|---|
| `monprojet/config.py` | chemins et paramètres | S3 |
| `monprojet/data.py` | chargement, nettoyage, features, découpage temporel | S3 |
| `monprojet/train.py` | entraînement, évaluation, sauvegarde | S3–S4 |
| `monprojet/predict.py` | chargement du modèle, prédiction | S4 |
| `monprojet/api/` | API FastAPI (`/health`, `/predict`) | S4–S6 |
| `ui/` | interface Streamlit | S3 → |
| `tests/` | tests pytest | S5–S6 |
| DVC | versionnement de `data/` | S7 |
| Docker, CI | conteneurisation et intégration continue | S8 |

## 7. Risques et limites

| Risque | Conséquence | Mesure |
|---|---|---|
| Fuite temporelle (utiliser le futur) | scores trop optimistes | découpage strictement chronologique, lags calculés sur le passé |
| Données manquantes ou compteur défaillant | modèle biaisé | nettoyage et règles documentées dans `data.py` |
| Changement d'usage du bâtiment (travaux, télétravail) | dérive du modèle | réentraînement périodique, suivi de la MAE |
| Événements rares (canicule, fermeture) | grosses erreurs ponctuelles | suivi de la RMSE, analyse des erreurs |
| Prévision météo nécessaire pour J+1 | en production, la température future n'est pas connue | utiliser la température prévue, ou un modèle sans météo en repli |

## 8. Répartition du travail

Pour des raisons techniques (machines indisponibles pendant une grande partie du projet), la répartition prévue au départ a été adaptée.

| Membre | Parties |
|---|---|
| EL BELLAOUI Amr | structure du dépôt, étude de conception, `config.py`, `data.py`, exploration (notebook), `train.py`, `predict.py`, API, CI, ADR, DVC |
| EL YOUNESSI Soulaimane | interface Streamlit (`ui/`), Dockerfile, docker-compose, tests de comportement, de l'interface et de Docker |
| BENLAAMA Issam | tests des données et du modèle (`test_data.py`, `test_train.py`, `test_predict.py`) |
| EL BERRANI Salaheddine | tests de l'API (`test_api.py`) et validation de l'installation en suivant le README |

## 9. Ce qui a changé entre la conception et la réalisation

Cette étude a été écrite au début du projet. Voici ce que la réalisation a précisé ou modifié, et pourquoi.

| Prévu | Réalisé | Raison |
|---|---|---|
| un bâtiment du BDG2, à choisir | `Hog_office_Betsy`, bureaux, 2016-2017, 17 544 heures | un immeuble de bureaux, avec deux ans de relevés horaires et la météo de son site |
| température, humidité et autres variables météo | température seule | un modèle plus simple pour commencer ; l'humidité et la température prévue restent des perspectives |
| lags H-24 et H-168 | lags H-24, H-48 et H-168, moyennes sur 24 h et 7 jours décalées de 24 h | aucune variable ne doit avoir moins de 24 h (horizon de prévision) |
| Random Forest ou Gradient Boosting | régression linéaire et *gradient boosting* (`HistGradientBoostingRegressor`) | le gradient boosting est rapide et gère les effets non linéaires ; choisi sur la validation (MAE 105,81 contre 142,34) |
| découpage temporel plus `TimeSeriesSplit` | découpage 2016 / 1er semestre 2017 / 2e semestre 2017, sans `TimeSeriesSplit` | une seule période de test, assumée dans les limites du rapport |
| critère : −10 % de MAE face à la baseline | **−45,2 %** sur le test (MAE 181,45 contre 330,89) : modèle accepté | — |
| route `/predict` | `POST /v1/prevision` (une date → 24 heures), `GET /health`, clé `X-API-Key` | une date suffit, l'API lit l'historique elle-même (ADR 003) |
| tests pytest | 51 tests sur un faux bâtiment, dont des tests de comportement du modèle, de l'interface, de Docker et de la fiche du modèle | les tests tournent partout, sans télécharger les 195 Mo |
| Docker et CI | image sans root avec contrôle de santé ; CI GitHub Actions (ruff, pytest, image) à chaque push | — |
