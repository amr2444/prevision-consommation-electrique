# ADR 009 : Le seuil d'alerte choisi par le coût

Date : 21/12/2026 · Auteurs : EL BELLAOUI Amr, BENLAAMA Issam, EL YOUNESSI Soulaimane, EL BERRANI Salaheddine

## Contexte
Le chef d'atelier trouve qu'il y a trop de pannes imprévues. Le seuil par défaut du starter est 0,3 ; dans notre ADR 004 (TP5), nous avions retenu 0,2 à l'œil, en comparant quelques seuils dans MLflow. Or les deux erreurs n'ont pas le même prix : une panne ratée coûte **10 000 DH** (arrêt de production, réparation en urgence), une fausse alerte **1 500 DH** (une inspection inutile). Le seuil doit se calculer à partir de ces coûts.

## Options étudiées
Mesures sur les 1 000 relevés de test (136 pannes) :

| Option | Seuil | Rappel | Précision | F1 | Pannes ratées | Fausses alertes | Coût (DH) |
|---|---|---|---|---|---|---|---|
| Seuil de notre ADR 004 | 0,20 | 0,838 | 0,543 | 0,659 | 22 | 96 | 364 000 |
| Seuil par défaut du starter | 0,30 | 0,750 | 0,622 | 0,680 | 34 | 62 | 433 000 |
| Le meilleur F1 | 0,35 | 0,721 | 0,649 | 0,683 | 38 | 53 | 459 500 |
| **Le moins cher** | **0,15** | **0,875** | **0,500** | **0,636** | **17** | **119** | **348 500** |

Le seuil théorique, si les probabilités étaient parfaitement calibrées, vaut 1 500 / (1 500 + 10 000) = 0,130 : très proche du seuil mesuré.

## Décision
**Seuil 0,15**, le moins cher des 19 seuils testés (de 0,05 à 0,95). Le F1 compte une panne ratée et une fausse alerte comme si elles coûtaient pareil ; ici, une panne ratée coûte presque 7 fois plus. Il vaut donc mieux alerter plus tôt. Le seuil est mis par défaut dans `maintai/config.py` (`MAINTAI_THRESHOLD`) et enregistré avec le modèle à l'entraînement.

## Conséquences
- Pour l'atelier, sur 1 000 relevés : **238 alertes** au lieu de 164, dont 119 vraies pannes ; **17 pannes ratées** au lieu de 34. Le coût baisse de 433 000 à 348 500 DH (−19,5 %).
- Une alerte sur deux est fausse : l'équipe doit l'accepter et le savoir (fiche du modèle).
- Un test de comportement garde ce niveau dans la CI : rappel ≥ 0,85 et précision ≥ 0,45 au seuil choisi.
- À surveiller : si les coûts changent ou si le modèle est réentraîné, relancer `python -m maintai.evaluation` et mettre l'ADR à jour.
