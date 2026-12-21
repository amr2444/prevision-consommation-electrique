# Fiche du modèle : prévision de la consommation électrique

Version : 1.0.0 · Date : 21/12/2026 · Équipe : EL BELLAOUI Amr, EL YOUNESSI Soulaimane, BENLAAMA Issam, EL BERRANI Salaheddine

## Ce que fait le modèle
Pour un jour J, le modèle prévoit la consommation électrique **heure par heure** (24 valeurs en kWh) d'un immeuble de bureaux, à partir de ce que l'on sait la veille au soir. C'est le gestionnaire du bâtiment qui décide quoi en faire (décaler des usages, anticiper un pic) : le modèle n'agit sur rien. Type : régression, `HistGradientBoostingRegressor` de scikit-learn (400 itérations, taux d'apprentissage 0,05), choisi contre une régression linéaire.

## Données
- Source : jeu public **Building Data Genome Project 2** (BDG2), bâtiment `Hog_office_Betsy` (bureaux), relevés horaires réels de 2016-2017, et température extérieure du site.
- 17 544 heures ; trous de 6 h au plus interpolés, trous plus longs et valeurs négatives écartés (`monprojet/data.py`).
- Cible : `consommation_kwh`.
- Variables (`FEATURES`) : `temperature`, `heure`, `jour_semaine`, `mois`, `week_end`, `ferie` (jours fériés fédéraux américains), `lag_24`, `lag_48`, `lag_168` (consommation 1, 2 et 7 jours avant), `moyenne_24h`, `moyenne_7j` (moyennes glissantes décalées de 24 h). Aucune variable n'a moins de 24 h : pas de fuite du futur.
- Découpage dans l'ordre du temps, jamais aléatoire (ADR 002) : entraînement 2016 (8 593 h), validation 1er semestre 2017 (4 344 h), test 2e semestre 2017 (4 416 h).
- Aucune donnée personnelle.

## Performances
Mesurées une seule fois sur la période de test (2e semestre 2017), jamais vue pendant le choix du modèle :

| | MAE (kWh) | RMSE (kWh) | MAPE |
|---|---|---|---|
| **Gradient boosting** | **181,45** | 273,51 | 35,34 % |
| Baseline « même heure, 7 jours avant » | 330,89 | 516,33 | 67,72 % |

Sur la validation, le gradient boosting avait une MAE de 105,81 kWh, contre 142,34 kWh pour la régression linéaire et 170,36 kWh pour la baseline. L'entraînement complet prend 36 s sur un portable sans carte graphique.

## Critère d'acceptation
Le modèle n'est mis en service que s'il réduit la MAE d'au moins **10 %** face à la baseline sur le test (`SEUIL_GAIN_MAE = 0.10` dans `monprojet/config.py`, justifié dans `docs/adr/001-seuil.md`). Gain obtenu : **45,2 %**, donc accepté. Sous ce seuil, `train.py` ne sauvegarde pas le modèle et l'API ne peut pas le servir.

## Comportement vérifié
`tests/test_comportement.py` vérifie, sur un faux bureau dont on connaît le rythme, que le modèle prévoit plus le jour que la nuit, moins le samedi qu'un jour ouvré, un pic pendant les heures de bureau, le même résultat quel que soit l'ordre des colonnes, et des valeurs plausibles (positives, au plus 1,5 fois le maximum observé).

## Limites
- Un seul bâtiment et deux années : les chiffres ne se transposent pas tels quels à un autre bâtiment (le critère relatif de 10 %, lui, si).
- Une seule période de test (été-automne 2017) : rien n'est mesuré sur l'hiver ; une validation croisée temporelle serait plus solide.
- La température du jour prévu est la température **mesurée** ; en production, il faudrait une température **prévue**, et l'erreur serait plus grande.
- Le modèle ne gagne pas tous les jours : le 15 août 2017, sa MAE (213,6 kWh) est un peu moins bonne que celle de la baseline (205,7 kWh) ; la soirée est mal prévue, et la MAPE reste élevée (35 %).
- Un changement d'usage du bâtiment (travaux, télétravail, nouveaux équipements) fait dériver le modèle : il faut suivre l'erreur réelle et réentraîner.

## Usage prévu
Prévu pour : aider le gestionnaire du bâtiment ou un logiciel de gestion technique (via l'API) à anticiper la courbe de consommation d'une journée et ses pics. Ne doit pas servir à : piloter automatiquement des équipements sans contrôle humain, facturer ou contester une facture, ni prévoir un autre bâtiment sans le réentraîner et le remesurer.
