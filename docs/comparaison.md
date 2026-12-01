# Comparaison des modèles et normalisations (Partie 1)

| Modèle | `standard` | `robust` | `minmax` | Meilleur réglage |
| :--- | :---: | :---: | :---: | :--- |
| `logreg` | 0.390 | 0.390 | 0.390 | `modele__C = 1.0` |
| `hgb` | 0.430 | 0.430 | 0.430 | `modele__learning_rate = 0.05`, `modele__max_depth = None` |
| `rf` | 0.417 | 0.417 | 0.417 | `modele__max_depth = None`, `modele__min_samples_leaf = 5` |
| `knn` | 0.337 | 0.317 | 0.351 | `modele__n_neighbors = 100` (`standard`/`minmax`), `50` (`robust`) |

## Réponses aux questions

1. **Impact de la normalisation :** Les arbres (`hgb`, `rf`) ne changent pas car ils découpent par **seuils** sur chaque variable. `knn` change le plus car il repose sur des **distances** entre observations. `logreg` ajuste des **poids** linéaires régularisés par `C`.
2. **`knn` + `RobustScaler` :** Sur `pdays`, la majorité des clients non recontactés valent `-1`, ce qui concentre les quartiles et déforme les distances calculées entre voisins.
3. **`k = 100` en bord de grille :** Il faut élargir la grille vers des valeurs plus grandes (ex. `[100, 150, 200]`) pour vérifier si le score continue d'augmenter.
4. **Recherche sur `train` uniquement :** Chercher sur `val` ou `test` introduirait une fuite d'information et fausserait l'évaluation finale.