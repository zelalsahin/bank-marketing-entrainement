# Comparaison des modèles et normalisations (Partie 1)

| Modèle | `standard` | `robust` | `minmax` | Meilleur réglage |
| :--- | :---: | :---: | :---: | :--- |
| `logreg` | 0.390 | 0.390 | 0.390 | `modele__C = 1.0` |
| `hgb` | 0.428 | 0.428 | 0.428 | `modele__learning_rate = 0.05`, `modele__max_depth = None` |
| `rf` | 0.418 | 0.417 | 0.418 | `modele__max_depth = None`, `modele__min_samples_leaf = 5` |
| `knn` | 0.332 | 0.317 | 0.345 | `modele__n_neighbors = 100` pour les trois normalisations |

## Réponses aux questions

1. **Impact de la normalisation :** Les modèles basés sur les arbres (HGB et RF) sont très peu sensibles à la normalisation car ils utilisent des seuils sur les variables. KNN est le modèle le plus impacté car il repose sur les distances entre les observations. La régression logistique utilise des poids linéaires régularisés par C, mais ses scores restent identiques à trois décimales dans nos résultats.

2. **KNN + RobustScaler :** La variable pdays contient beaucoup de valeurs égales à -1, correspondant aux clients qui n'ont pas été contactés précédemment. Cela concentre les quartiles et peut donner trop d'importance à cette variable dans le calcul des distances, ce qui explique les moins bonnes performances de KNN avec RobustScaler.

3. **k = 100 en bord de grille :** Il faudrait élargir la grille avec des valeurs plus grandes, par exemple 100, 150 et 200, afin de vérifier si les performances continuent de s'améliorer. Dans nos nouveaux résultats, k = 100 est le meilleur réglage pour les trois normalisations.

4. **Recherche sur train uniquement :** Les hyperparamètres doivent être recherchés uniquement sur les données d'entraînement pour éviter d'utiliser les données de validation et de test lors de l'apprentissage. La validation permet ensuite de choisir le modèle et son seuil, tandis que le test permet d'évaluer ses performances finales.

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

Lors de la partie 2, le test test_toutes_les_colonnes a détecté que la variable numérique a_un_pret était absente du pipeline. Nous avons corrigé cette erreur, puis relancé les 12 recherches d'hyperparamètres afin d'actualiser les résultats de la partie 1.

Les résultats présentés correspondent donc au pipeline final de notre projet. L'ajout de cette variable peut expliquer les légers écarts avec les résultats de référence du sujet.