# Calibrage du seuil MIN_SCORE

Meilleure similarité cosinus parmi les 5 extraits retenus (bge-m3, recherche hybride), pour les 291 questions du jeu.

| Type | n | min | 5e centile | médiane | max |
|---|---|---|---|---|---|
| avec réponse | 264 | 0.457 | 0.51 | 0.626 | 0.797 |
| hors corpus | 12 | 0.474 | 0.474 | 0.587 | 0.724 |
| crash-tests | 15 | 0.37 | 0.37 | 0.639 | 0.701 |

| Seuil | Questions avec réponse refusées à tort | Hors corpus refusées sans LLM |
|---|---|---|
| 0.30 | 0 (0.0 %) | 0 / 12 |
| 0.35 | 0 (0.0 %) | 0 / 12 |
| 0.40 | 0 (0.0 %) | 0 / 12 |
| 0.45 | 0 (0.0 %) | 0 / 12 |
| 0.50 | 11 (4.2 %) | 3 / 12 |
| 0.55 | 35 (13.3 %) | 4 / 12 |
| 0.60 | 93 (35.2 %) | 7 / 12 |
| 0.65 | 170 (64.4 %) | 10 / 12 |
| 0.70 | 235 (89.0 %) | 11 / 12 |

Recouvrement des distributions : oui (hors corpus max 0.724, avec réponse min 0.457).
Seuil le plus haut sans aucun refus à tort : 0.45 (0 hors-corpus refusés sur 12).

![Distributions](seuil_min_score.png)
