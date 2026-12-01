from pathlib import Path

import pytest

from bank_marketing_entrainement.data.load import load_bank_data
from bank_marketing_entrainement.features.build import build_features, build_target

# 2 000 clients tirés de bank-full.csv
SAMPLE = Path(__file__).parent / "data" / "bank_sample.csv"


@pytest.fixture(scope="session")
def jeu():
    df = load_bank_data(SAMPLE)
    return build_features(df), build_target(df)
