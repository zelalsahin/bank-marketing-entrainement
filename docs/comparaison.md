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

## Partie 3 — Comparaison des modèles avec MLflow

Les quatre modèles ont été entraînés avec la normalisation StandardScaler. Les résultats ont été enregistrés dans MLflow, puis triés par coût de validation croissant.

| Modèle | cout_val (€) | cv_pr_auc | Seuil |
|---|---:|---:|---:|
| HGB | 28 395 | 0,428 | 0,10 |
| RF | 29 685 | 0,418 | 0,15 |
| Logreg | 32 185 | 0,390 | 0,10 |
| KNN | 32 620 | 0,332 | 0,10 |

### 1. Quel modèle choisissez-vous et pourquoi ?

Nous choisissons HGB car il possède le coût de validation le plus faible (28 395 €), ainsi que la meilleure PR AUC en validation croisée (0,428). Il permet donc de minimiser le coût de la campagne bancaire parmi les quatre modèles comparés.

### 2. Pourquoi choisir sur cout_val et pas sur cout_test ?

L'ensemble de validation sert à choisir le meilleur modèle et son seuil. L'ensemble de test doit rester indépendant afin d'évaluer les performances finales du modèle. Choisir le modèle à partir de cout_test pourrait biaiser cette évaluation.

### Remarque sur les résultats

Les résultats diffèrent légèrement des valeurs de référence du sujet. Notre pipeline contient une variable numérique supplémentaire, a_un_pret, ajoutée à la suite d'une erreur détectée par les tests de la partie 2. Cette modification peut expliquer les écarts observés.