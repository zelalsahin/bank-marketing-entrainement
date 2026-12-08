import argparse
import hashlib
import subprocess

import mlflow
import mlflow.sklearn
import numpy as np
from sklearn.metrics import average_precision_score

from bank_marketing_entrainement.data.load import DATA_PATH
from bank_marketing_entrainement.data.split import SEED, charger_et_decouper
from bank_marketing_entrainement.models.evaluate import cout_metier, meilleur_seuil
from bank_marketing_entrainement.models.pipeline import MODELES, SCALERS
from bank_marketing_entrainement.models.tuning import rechercher

MODEL_NAME = "bank-marketing"  # NOUVEAU 1 : le nom du modèle dans le registre

SEUILS = np.round(np.arange(0.05, 0.55, 0.05), 2)

TRUSTED_TYPES = [
    "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor",
    "sklearn.model_selection._split.StratifiedKFold",
    "sklearn.tree._tree.Tree",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="logreg", choices=MODELES)
    parser.add_argument("--scaler", default="standard", choices=list(SCALERS))
    parser.add_argument("--register", action="store_true")  # NOUVEAU 2 : inscrire au registre ?
    args = parser.parse_args()

    X_train, X_val, X_test, y_train, y_val, y_test = charger_et_decouper()

    # Empreinte du fichier de données
    with open(DATA_PATH, "rb") as fichier:
        md5 = hashlib.md5(fichier.read()).hexdigest()

    # Vérification de l'état du dépôt Git
    dirty = (
        subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        != ""
    )

    # NOUVEAU 3 : un candidat à la prod vient d'un code commité
    if args.register and dirty:
        raise SystemExit("Refusé : commitez d'abord avant --register.")

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("bank-marketing")

    with mlflow.start_run(run_name=f"{args.model}-{args.scaler}"):
        recherche = rechercher(args.model, args.scaler, X_train, y_train)
        pipeline = recherche.best_estimator_

        proba_val = pipeline.predict_proba(X_val)[:, 1]
        seuil, cout_val = meilleur_seuil(y_val, proba_val, SEUILS)

        proba_test = pipeline.predict_proba(X_test)[:, 1]

        mlflow.log_params(
            {
                "model": args.model,
                "scaler": args.scaler,
                "seuil": seuil,
                "seed": SEED,
                **recherche.best_params_,
            }
        )

        mlflow.log_metrics(
            {
                "cv_pr_auc": recherche.best_score_,
                "pr_auc": average_precision_score(y_test, proba_test),
                "cout_val": cout_val,
                "cout_test": cout_metier(y_test, proba_test, seuil),
            }
        )

        # NOUVEAU 4 : le tag candidat, et l'inscription au registre
        mlflow.set_tags(
            {
                "data_md5": md5,
                "git_dirty": dirty,
                "candidat": args.register,
            }
        )

        mlflow.sklearn.log_model(
            pipeline,
            name="model",
            skops_trusted_types=TRUSTED_TYPES,
            registered_model_name=MODEL_NAME if args.register else None,
        )

        print(f"{args.model}-{args.scaler} : seuil={seuil}, cout_val={cout_val:.0f} €")


if __name__ == "__main__":
    main()