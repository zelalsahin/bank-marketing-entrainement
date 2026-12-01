import pytest

from bank_marketing_entrainement.models.pipeline import MODELES, build_pipeline
from bank_marketing_entrainement.models.tuning import GRILLES, rechercher


@pytest.mark.parametrize("model", MODELES)
def test_params_grille_valides(model):
    pipe = build_pipeline(model)
    params_test = {nom: valeurs[0] for nom, valeurs in GRILLES[model].items()}
    pipe.set_params(**params_test)


def test_rechercher_logreg_best_params(jeu):
    X, y = jeu
    search = rechercher("logreg", "standard", X, y)
    assert search.best_params_["modele__C"] in GRILLES["logreg"]["modele__C"]

    