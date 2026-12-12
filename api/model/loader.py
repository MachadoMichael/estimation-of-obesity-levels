import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import joblib
import sklearn
from sklearn.pipeline import Pipeline

from config import METADATA_PATH, MODEL_PATH


@dataclass(frozen=True)
class ModelArtifacts:
    """Modelo treinado e os metadados gerados junto com ele no notebook."""

    model: Pipeline
    metadata: dict

    @property
    def classes(self) -> list[str]:
        return self.metadata["classes"]

    @property
    def numeric_features(self) -> dict[str, dict[str, float]]:
        return self.metadata["numeric_features"]

    @property
    def categorical_features(self) -> dict[str, list[str]]:
        return self.metadata["categorical_features"]


def load_artifacts(model_path: Path = MODEL_PATH, metadata_path: Path = METADATA_PATH) -> ModelArtifacts:
    """Carrega o modelo e seus metadados, garantindo que a versão do scikit-learn é a do treinamento."""
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    trained_version = metadata["sklearn_version"]
    if trained_version != sklearn.__version__:
        raise RuntimeError(
            f"Modelo treinado com scikit-learn {trained_version}, "
            f"mas o ambiente usa {sklearn.__version__}. Instale as versões do requirements.txt."
        )

    return ModelArtifacts(model=joblib.load(model_path), metadata=metadata)


@lru_cache(maxsize=1)
def get_artifacts() -> ModelArtifacts:
    """Retorna os artefatos do modelo padrão, carregados uma única vez por processo."""
    return load_artifacts()
