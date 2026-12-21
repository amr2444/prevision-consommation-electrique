# ADR 008 : Réponses et citations de l'assistant

Date : 21/12/2026 · Auteurs : EL BELLAOUI Amr, BENLAAMA Issam, EL YOUNESSI Soulaimane, EL BERRANI Salaheddine

## Contexte
L'assistant répond aux questions des techniciens à partir des 18 documents de l'atelier. Une réponse sans source ne peut pas être vérifiée, et une réponse inventée peut faire prendre une mauvaise décision sur une machine. Il faut fixer combien de passages le LLM lit (k), à partir de quelle proximité un passage est jugé pertinent (`SCORE_MIN`), comment les sources sont citées, et ce que fait l'assistant quand rien ne convient.

## Options étudiées
1. **Aucun seuil, le LLM juge seul** : il reçoit toujours les k morceaux, même sans rapport, et doit dire « je ne trouve pas ». Un appel à 10–40 s pour chaque question hors sujet, et un risque de réponse inventée à partir d'un passage lointain.
2. **Un seuil haut (0,45)** : écarte davantage de questions hors corpus, mais fait perdre de bonnes questions (2 sur 15 dans les mesures du polycopié).
3. **Un seuil bas (0,35), puis la règle 2 de la consigne et la vérification des sources** : le seuil écarte les questions sans rapport, la consigne et le code font le reste.

Pour les citations : laisser le modèle écrire les sources dans le texte (invérifiable), ou un champ `sources` obligatoire dans le formulaire JSON imposé, vérifié par le code.

## Mesures
| | Nos mesures | Référence du polycopié |
|---|---|---|
| 5 questions jugées à la main (3 du corpus, 2 hors corpus) : justes / fausses citées / « Je ne trouve pas » | Corpus : 1 juste, 2 fausses citées, 0 abandon ; hors corpus : 1 « Je ne trouve pas », 1 réponse à côté | 15 du corpus : 10 justes, 3 fausses citées, 2 abandons ; 5 hors corpus : 4 « Je ne trouve pas » |
| Meilleur cosinus des questions du corpus | non mesuré (nous reprenons 0,415 à 0,733) | 0,415 à 0,733 |
| Meilleur cosinus des questions hors corpus | capitale du Maroc : **0,198** ; batterie de chariot : **0,488** | 0,198 à 0,616 |
| Temps d'une réponse | 14,3 à 32,7 s ; **4,5 s** sans morceau retenu | 10 à 40 s ; ≈ 3,5 s sans morceau retenu |

Les deux familles de cosinus se chevauchent : aucun seuil ne les sépare parfaitement. Notre mesure le confirme : la capitale (0,198) est écartée par le seuil, mais la batterie (0,488) le franchit, car le manuel parle bien des batteries de chariot (leur charge, pas leur durée de vie). Le modèle a alors répondu à côté (« une charge dure huit heures ») au lieu d'appliquer la règle 2. Pour l'écarter par le seuil, il faudrait monter au-dessus de 0,488, ce qui ferait perdre des questions du corpus (la plus faible est à 0,415).

## Décision
- **k = 3** morceaux de 150 mots (cohérent avec l'ADR 007 du TP8).
- **`SCORE_MIN = 0,35`** : juste sous la plus faible bonne question ; s'il ne reste aucun morceau, le LLM n'est **pas appelé** et l'assistant répond exactement « Je ne trouve pas la réponse dans les documents. ».
- **Citations** : champ `sources: list[str]` **obligatoire** (sans valeur par défaut) dans le formulaire imposé à Ollama. Le code ne garde que les sources réellement données au modèle, sans doublon ; s'il n'en reste aucune, la réponse est remplacée par « Je ne trouve pas ».
- Un JSON illisible vaut aussi « Je ne trouve pas ».

Raison principale : mieux vaut un abandon qu'une réponse inventée ; un technicien peut chercher ailleurs, pas deviner qu'une réponse citée est fausse.

## Conséquences
- **Facilité** : chaque réponse rendue indique d'où elle vient ; les questions sans rapport coûtent 3,5 s au lieu de 10 à 40.
- **Ce qu'on accepte** : des abandons sur des questions dont la réponse existe (la pression des prises d'air), et des réponses fausses mais citées, que le code ne peut pas détecter.
- **À surveiller** : relire régulièrement un échantillon de réponses avec leurs documents ; ajuster le seuil si le corpus change ; MaintAI affiche la réponse, il n'agit jamais à partir d'elle.
