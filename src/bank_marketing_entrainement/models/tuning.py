import argparse

from sklearn.model_selection import GridSearchCV, StratifiedKFold

from bank_marketing_entrainement.data.split import charger_et_decouper
from bank_marketing_entrainement.models.pipeline import MODELES, SCALERS, build_pipeline

GRILLES: dict[str, dict[str, list]] = {
    "logreg": {
        "modele__C": [0.01, 0.1, 1.0],
    },
    "hgb": {
        "modele__learning_rate": [0.05, 0.1],
        "modele__max_depth": [3, None],
    },
    "rf": {
        "modele__max_depth": [10, None],
        "modele__min_samples_leaf": [1, 5],
    },
    "knn": {
        "modele__n_neighbors": [25, 50, 100],
    },
}


def rechercher(model: str, scaler: str, X, y) -> GridSearchCV:
    if model not in GRILLES:
        raise ValueError(f"Grille absente pour le modèle: {model}")
    pipe = build_pipeline(model=model, scaler=scaler)
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    search = GridSearchCV(
        estimator=pipe,
        param_grid=GRILLES[model],
        scoring="average_precision",
        cv=cv,
        n_jobs=-1,
    )
    search.fit(X, y)
    return search


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, choices=MODELES)
    parser.add_argument("--scaler", required=True, choices=list(SCALERS))
    args = parser.parse_args()

    X_train, _, _, y_train, _, _ = charger_et_decouper()
    search = rechercher(args.model, args.scaler, X_train, y_train)

    for mean_score, params in zip(
        search.cv_results_["mean_test_score"],
        search.cv_results_["params"],
        strict=True,
    ):
        print(f"Essai {params} -> PR AUC (CV) = {mean_score:.3f}")

    print(f"Meilleurs paramètres : {search.best_params_}")
    print(f"Meilleur résultat : PR AUC (CV) = {search.best_score_:.3f}")


if __name__ == "__main__":
    main()
    