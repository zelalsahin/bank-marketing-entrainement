import pandas as pd
from sklearn.model_selection import train_test_split

from bank_marketing_entrainement.data.load import load_bank_data
from bank_marketing_entrainement.features.build import build_features, build_target

SEED = 42  # même découpage à chaque lancement
TEST_SIZE = 0.2  # 20 % du fichier pour le test
VAL_SIZE = 0.25  # 25 % du reste pour la validation


def charger_et_decouper() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame,
    pd.Series, pd.Series, pd.Series
]:
    """60 % train, 20 % validation, 20 % test."""

    df = load_bank_data()
    X = build_features(df)
    y = build_target(df)

    # 1er découpage : 80 % temp et 20 % test
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y,
        test_size=TEST_SIZE,
        random_state=SEED,
        stratify=y
    )

    # 2e découpage : 60 % train et 20 % validation
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp,
        test_size=VAL_SIZE,
        random_state=SEED,
        stratify=y_temp
    )

    return X_train, X_val, X_test, y_train, y_val, y_test


# Que fait stratify ?
# Le paramètre stratify permet de conserver la même proportion
# de clients ayant souscrit (11,7 %) dans les trois ensembles :
# train, validation et test.
# Cela permet d'éviter un déséquilibre entre les ensembles.
# Lors du deuxième découpage, on utilise y_temp car on découpe
# uniquement les données restantes après avoir séparé le test.