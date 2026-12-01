import numpy as np
import pytest

from bank_marketing_entrainement.models.pipeline import (
    CATEGORIELLES,
    MODELES,
    NUMERIQUES,
    SCALERS,
    TAUX_MOIS,
    build_pipeline,
)


def test_toutes_les_colonnes(jeu):
    X, _ = jeu
    assert sorted(NUMERIQUES + CATEGORIELLES + TAUX_MOIS) == sorted(X.columns)


@pytest.mark.parametrize("model", MODELES)
def test_proba_entre_0_et_1(jeu, model):
    X, y = jeu
    proba = build_pipeline(model).fit(X, y).predict_proba(X)[:, 1]
    assert ((proba >= 0) & (proba <= 1)).all()


@pytest.mark.parametrize("scaler", list(SCALERS))
def test_normalisation_choisie(scaler):
    pipe = build_pipeline("logreg", scaler)
    assert isinstance(pipe.named_steps["preparation"].transformers[0][1], SCALERS[scaler])


def test_deterministe(jeu):
    X, y = jeu
    p1, p2 = (build_pipeline("hgb").fit(X, y).predict_proba(X) for _ in range(2))
    assert np.allclose(p1, p2)


def test_categorie_inconnue(jeu):
    X, y = jeu
    nouveau = X.head(1).assign(job="astronaut")
    assert build_pipeline("logreg").fit(X, y).predict_proba(nouveau).shape == (1, 2)


@pytest.mark.parametrize(("model", "scaler"), [("arbre", "standard"), ("logreg", "log")])
def test_noms_inconnus(model, scaler):
    with pytest.raises(ValueError):
        build_pipeline(model, scaler)


# Explication des six tests :
#
# 1. test_toutes_les_colonnes :
# Vérifie que chaque colonne est utilisée une seule fois.
# Sans ce test, une colonne pourrait être oubliée ou utilisée deux fois.
#
# 2. test_proba_entre_0_et_1 :
# Vérifie que les probabilités des modèles sont comprises entre 0 et 1.
# Sans ce test, des probabilités invalides pourraient passer inaperçues.
#
# 3. test_normalisation_choisie :
# Vérifie que la normalisation demandée est bien utilisée.
# Sans ce test, le pipeline pourrait utiliser une mauvaise normalisation.
#
# 4. test_deterministe :
# Vérifie que deux entraînements identiques donnent les mêmes résultats.
# Sans ce test, les résultats pourraient ne pas être reproductibles.
#
# 5. test_categorie_inconnue :
# Vérifie que le pipeline accepte une catégorie jamais rencontrée.
# Sans ce test, une nouvelle catégorie pourrait faire échouer la prédiction.
#
# 6. test_noms_inconnus :
# Vérifie qu'un modèle ou un scaler inconnu déclenche une ValueError.
# Sans ce test, un nom invalide pourrait être accepté.
