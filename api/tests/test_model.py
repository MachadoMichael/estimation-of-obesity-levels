"""Quality gate do modelo: impede a implantação de um modelo que não atenda aos requisitos de desempenho.

Para validar um modelo candidato antes de substituir o atual:
    MODEL_PATH=caminho/do/candidato.pkl pytest tests/test_model.py
"""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, recall_score

from model.loader import ModelArtifacts

MIN_ACCURACY = 0.90
MIN_F1_MACRO = 0.88
MIN_RECALL_PER_CLASS = 0.80


def classify_by_bmi(bmi: float) -> str:
    """Regra simples de IMC (limites da OMS), usada como referência mínima no notebook."""
    limits = [
        (18.5, "Insufficient_Weight"),
        (25, "Normal_Weight"),
        (27.5, "Overweight_Level_I"),
        (30, "Overweight_Level_II"),
        (35, "Obesity_Type_I"),
        (40, "Obesity_Type_II"),
    ]
    return next((label for limit, label in limits if bmi < limit), "Obesity_Type_III")


def test_accuracy_meets_minimum(test_data, predictions):
    _, target = test_data
    accuracy = accuracy_score(target, predictions)
    assert accuracy >= MIN_ACCURACY, f"Acurácia {accuracy:.3f} abaixo do mínimo de {MIN_ACCURACY}"


def test_f1_macro_meets_minimum(test_data, predictions):
    _, target = test_data
    f1_macro = f1_score(target, predictions, average="macro")
    assert f1_macro >= MIN_F1_MACRO, f"F1-macro {f1_macro:.3f} abaixo do mínimo de {MIN_F1_MACRO}"


def test_every_class_meets_minimum_recall(artifacts: ModelArtifacts, test_data, predictions):
    _, target = test_data
    recalls = recall_score(target, predictions, labels=artifacts.classes, average=None)
    below_minimum = {
        label: round(float(recall), 3)
        for label, recall in zip(artifacts.classes, recalls, strict=True)
        if recall < MIN_RECALL_PER_CLASS
    }
    assert not below_minimum, f"Classes com recall abaixo de {MIN_RECALL_PER_CLASS}: {below_minimum}"


def test_model_outperforms_bmi_rule(test_data, predictions):
    features, target = test_data
    bmi = features["Weight"] / features["Height"] ** 2
    rule_accuracy = accuracy_score(target, bmi.apply(classify_by_bmi))
    model_accuracy = accuracy_score(target, predictions)
    assert model_accuracy > rule_accuracy, (
        f"O modelo ({model_accuracy:.3f}) não supera a regra simples de IMC ({rule_accuracy:.3f})"
    )


def test_probabilities_are_valid(artifacts: ModelArtifacts, test_data):
    features, _ = test_data
    probabilities = artifacts.model.predict_proba(features)
    assert probabilities.shape == (len(features), len(artifacts.classes))
    assert np.allclose(probabilities.sum(axis=1), 1)


def test_predictions_use_only_known_classes(artifacts: ModelArtifacts, predictions):
    assert set(pd.unique(predictions)) <= set(artifacts.classes)
