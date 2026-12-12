import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "ml_artifacts"

# Permite apontar para um modelo candidato sem alterar o código (ex.: validar um novo modelo no quality gate)
MODEL_PATH = Path(os.getenv("MODEL_PATH", ARTIFACTS_DIR / "model.pkl"))
METADATA_PATH = Path(os.getenv("METADATA_PATH", ARTIFACTS_DIR / "model_metadata.json"))
TEST_DATASET_PATH = ARTIFACTS_DIR / "test_dataset.csv"

TARGET_COLUMN = "NObeyesdad"
