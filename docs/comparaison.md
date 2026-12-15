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

## Séance 4 — Registre de modèles

Les 4 modèles ont été inscrits au registre `bank-marketing` avec `--register` (versions 1 à 4). `promote.py` trie les candidats par `cout_val` :
- `@champion` : version 2, hgb (28 395 €)
- `@challenger` : version 3, rf (29 685 €)

En chargeant `models:/bank-marketing@champion`, on obtient une probabilité de souscription de 0,033 pour le 1er client. Le sujet attend 0,034 ; l'écart vient de la variable `a_un_pret`.

### 1. Pourquoi l'API chargera-t-elle @champion et non la version 2 ?
Une version est figée : « version 2 » désignera toujours ce modèle hgb. Si un meilleur modèle arrive (version 5, par exemple), il suffit de déplacer l'alias @champion vers lui. L'API, qui charge `@champion`, utilise alors le nouveau modèle sans qu'on modifie ni redéploie son code. On peut aussi revenir en arrière en remettant l'alias sur l'ancienne version.

### 2. Pourquoi le challenger doit-il être un autre type de modèle ?
Le challenger est la solution de secours. Si c'était un autre réglage de hgb, il aurait les mêmes faiblesses que le champion et risquerait de se tromper sur les mêmes clients. Un modèle d'un autre type, comme rf (une moyenne d'arbres au lieu du boosting), se comporte différemment : c'est un vrai plan B si le champion se dégrade, par exemple en cas de dérive des données.

## Séance 4 — Dérive et réentraînement continu

### Résultats
- `lot_1` et `lot_2` : pas de dérive (PSI < 0,2 sur age, balance et campaign).
- `lot_3` : dérive (PSI > 0,2 sur les trois colonnes).
- Réentraînement sur `lot_3` : ancien modèle 43 100 €, nouveau modèle 17 140 € → le nouveau devient `@champion` (version 5).
  Le sujet attend 44 450 € / 17 625 € ; l'écart vient de `a_un_pret`.

### 1. Pourquoi exclure month du calcul du PSI ?
Les clients sont rangés par date : chaque lot couvre seulement quelques mois, alors que l'historique en couvre beaucoup. La répartition des mois change donc forcément d'un lot à l'autre (PSI > 10), mais c'est juste l'effet de la saison et du calendrier, pas un vrai changement de clientèle. Si on gardait month, on détecterait une « dérive » à chaque lot et on réentraînerait sans raison.

### 2. Le contrat de la séance 2 et lot_3
Notre contrat accepte lot_3 : nos règles sont larges (âge entre 18 et 100 ans) et tout `bank-full.csv` les respecte déjà. Le contrat du sujet le refuse, très probablement à cause de la règle sur l'âge maximum : lot_3 contient des clients jusqu'à 95 ans, alors que l'historique s'arrête à 83 ans. Surtout, 18,3 % des clients de lot_3 ont plus de 60 ans, contre 0,2 % dans l'historique.

Ce n'est pas une erreur dans les données mais une dérive : ces âges sont réels et plausibles, c'est la population contactée par la banque qui a changé (beaucoup plus de retraités en fin de période). Il ne faut donc pas rejeter ces clients, mais réentraîner le modèle, et mettre à jour le contrat pour qu'il accepte ces âges.

### 3. Pourquoi ne pas juger le nouveau modèle sur tout lot_3 ?
Le nouveau modèle apprend sur une moitié de lot_3 (`appris`). Si on le jugeait sur tout lot_3, il serait évalué en partie sur des clients qu'il a déjà vus : son coût serait trop optimiste et la comparaison injuste pour l'ancien modèle. On garde donc l'autre moitié (`juge`), qu'aucun des deux modèles n'a vue, pour les comparer sur les mêmes clients.

### 4. L'étape (détection de la dérive)
On compare la distribution de trois colonnes (age, balance, campaign) entre l'historique (les 30 000 premiers clients, sur lesquels le modèle en production a appris) et le dernier lot arrivé. Pour chaque colonne, on découpe l'historique en 10 intervalles (déciles), on compte la part de clients dans chaque intervalle pour l'historique et pour le lot, puis on calcule le PSI : il vaut 0 si les répartitions sont identiques et augmente quand elles s'écartent. Il y a dérive dès qu'une seule colonne a un PSI supérieur à 0,2.

### 5. L'étape (réentraînement)
On compare deux modèles hgb : l'ancien, entraîné sur l'historique seul, et le nouveau, entraîné sur l'historique, les lots reçus et une moitié du dernier lot. Les deux sont jugés sur les mêmes clients : l'autre moitié du dernier lot, qu'aucun n'a vue. On calcule le coût métier de chacun au seuil 0,1 (5 € par appel, 50 € par souscripteur manqué). Le nouveau modèle est inscrit au registre et ne devient `@champion` que s'il coûte moins cher que l'ancien ; sinon il devient `@challenger`.

### 6. Les hyperparamètres du modèle réentraîné
Non : `build_pipeline("hgb")` utilise les valeurs par défaut de HistGradientBoostingClassifier (learning_rate = 0,1, max_depth = None), alors que le champion du TP 3 avait été réglé par la recherche (learning_rate = 0,05). Refaire la recherche à chaque réentraînement serait plus juste, mais beaucoup plus long. En pratique, on réutilise les meilleurs hyperparamètres trouvés, et on ne relance la recherche que de temps en temps, ou quand le nouveau modèle ne fait pas mieux que l'ancien.