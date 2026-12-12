import numpy as np
import pandas as pd
import pytest

from config import METADATA_PATH, MODEL_PATH, TARGET_COLUMN, TEST_DATASET_PATH
from model.loader import ModelArtifacts, load_artifacts


@pytest.fixture(scope="session")
def artifacts() -> ModelArtifacts:
    """Modelo sob avaliação: o padrão ou o candidato indicado pela variável de ambiente MODEL_PATH."""
    return load_artifacts(MODEL_PATH, METADATA_PATH)


@pytest.fixture(scope="session")
def test_data() -> tuple[pd.DataFrame, pd.Series]:
    """Conjunto de teste exportado pelo notebook, nunca usado no treinamento."""
    data = pd.read_csv(TEST_DATASET_PATH)
    return data.drop(columns=TARGET_COLUMN), data[TARGET_COLUMN]


@pytest.fixture(scope="session")
def predictions(artifacts: ModelArtifacts, test_data: tuple[pd.DataFrame, pd.Series]) -> np.ndarray:
    """Previsões do modelo sob avaliação para o conjunto de teste."""
    features, _ = test_data
    return artifacts.model.predict(features)
