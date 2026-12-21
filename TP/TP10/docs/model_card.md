# Fiche du modèle : MaintAI, prédiction de panne

Version : 1.0.0 · Date : 21/12/2026 · Équipe : EL BELLAOUI Amr, BENLAAMA Issam, EL YOUNESSI Soulaimane, EL BERRANI Salaheddine

## Ce que fait le modèle
Le modèle reçoit un relevé de capteurs d'une machine (température, vibration, charge, heures de fonctionnement) et rend la probabilité d'une panne prochaine. Au-dessus du seuil d'alerte, l'API signale la machine ; c'est le **chef d'équipe** qui décide d'une inspection, jamais le modèle. Type : régression logistique sur variables standardisées (pipeline scikit-learn `scale` puis `clf`).

## Données
Données **synthétiques**, générées par `maintai/dataset.py` (graine fixe) : 5 000 relevés, aucune donnée réelle ni personnelle. Quatre variables : `temperature_c` (°C), `vibration_mm_s` (mm/s), `load_pct` (% de charge), `runtime_hours` (heures depuis la dernière révision). Cible : panne (1) ou non (0), taux de panne 13,6 %. Découpage stratifié : 4 000 relevés d'entraînement, 1 000 de test.

## Performances
Sur les 1 000 relevés de test, au seuil 0,15 :

| | rappel | précision | F1 | exactitude |
|---|---|---|---|---|
| MaintAI (seuil 0,15) | 0,875 | 0,500 | 0,636 | 0,864 |
| « jamais de panne » | 0,000 | 0,000 | 0,000 | 0,864 |

L'exactitude est la même : elle ne distingue pas les deux, car les pannes sont rares. Le modèle voit 119 pannes sur 136 ; la méthode « jamais de panne » n'en voit aucune. Mesures sans seuil : AUC 0,944, average precision 0,76.

## Seuil d'alerte
Seuil utilisé : 0,15

Choisi par le coût (ADR 009) : une panne ratée coûte 10 000 DH, une fausse alerte 1 500 DH. Sur le jeu de test, 0,15 est le seuil le moins cher : 17 pannes ratées et 119 fausses alertes, soit 348 500 DH pour 1 000 relevés, contre 433 000 DH à l'ancien seuil 0,3 et 459 500 DH au seuil du meilleur F1 (0,35). Le seuil théorique, si les probabilités étaient parfaitement calibrées, est 0,130. Le seuil est enregistré avec le modèle à l'entraînement (`MAINTAI_THRESHOLD`, par défaut 0,15 dans `maintai/config.py`).

## Ce qui compte pour le modèle
Ordre des variables, le même avec les coefficients (effet d'un écart-type sur le logit) et avec l'importance par permutation : `vibration_mm_s` (2,164 ; 0,519), `temperature_c` (1,370 ; 0,171), `load_pct` (1,248 ; 0,162), `runtime_hours` (0,718 ; 0,055). Toutes augmentent le risque. Pour une alerte, `POST /v1/explain` rend la base (logit d'un relevé moyen, −3,728) et la contribution de chaque variable : base + contributions = logit, exactement (valeurs SHAP d'une régression logistique). Ces explications décrivent le **modèle**, pas la cause physique de la panne.

## Limites
- Données synthétiques : la règle qui les génère est simple et connue ; sur de vraies machines, les performances seront plus basses et devront être remesurées.
- Variables absentes : ni le type de machine, ni l'historique des pannes, ni l'entretien récent, ni la tendance dans le temps (un seul relevé à la fois).
- Hors des plages d'entraînement (par exemple plus de 12,1 mm/s, plus de 89 °C ou plus de 20 000 h), la probabilité est extrapolée sans garantie.
- Le seuil dépend des coûts estimés (10 000 et 1 500 DH) : s'ils changent, il faut relancer `python -m maintai.evaluation`.
- Une alerte sur deux est fausse (précision 0,5) : c'est un choix assumé, pas un défaut à cacher.

## Usage prévu
Prévu pour : prioriser les inspections de l'atelier, en signalant les machines à risque et en expliquant pourquoi. Ne doit pas servir à : arrêter une machine automatiquement, évaluer ou sanctionner un technicien, ni remplacer les seuils de sécurité des procédures (par exemple l'arrêt au-delà de 15 mm/s de vibration).
