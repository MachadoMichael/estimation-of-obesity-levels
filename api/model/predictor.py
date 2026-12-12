import pandas as pd

from model.loader import ModelArtifacts
from schemas.prediction import PredictionRequest, PredictionResponse

LABELS_PT = {
    "Insufficient_Weight": "Abaixo do peso",
    "Normal_Weight": "Peso normal",
    "Overweight_Level_I": "Sobrepeso nível I",
    "Overweight_Level_II": "Sobrepeso nível II",
    "Obesity_Type_I": "Obesidade tipo I",
    "Obesity_Type_II": "Obesidade tipo II",
    "Obesity_Type_III": "Obesidade tipo III",
}


class Predictor:
    """Classifica o nível de obesidade a partir dos dados validados de uma pessoa."""

    def __init__(self, artifacts: ModelArtifacts) -> None:
        self._model = artifacts.model

    def predict(self, request: PredictionRequest) -> PredictionResponse:
        features = pd.DataFrame([request.to_model_features()])

        label = self._model.predict(features)[0]
        probabilities = self._model.predict_proba(features)[0]
        confidence = probabilities[list(self._model.classes_).index(label)]

        return PredictionResponse(
            label=label,
            label_pt=LABELS_PT[label],
            confidence=round(float(confidence), 2),
        )
