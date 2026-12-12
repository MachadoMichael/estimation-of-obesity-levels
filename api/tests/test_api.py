"""Testes de integração da API: rotas, validação da entrada e coerência entre o contrato e o modelo."""

import pytest

from app import create_app
from model.loader import ModelArtifacts
from schemas.prediction import PredictionRequest
from schemas.system import build_form_options

VALID_PAYLOAD = PredictionRequest.model_config["json_schema_extra"]["example"]
OPTIONS_BY_COLUMN = {
    field.serialization_alias: option
    for field, option in zip(PredictionRequest.model_fields.values(), build_form_options().fields, strict=True)
}


@pytest.fixture(scope="module")
def client():
    return create_app().test_client()


def test_home_redirects_to_documentation(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/openapi/swagger")


def test_health_reports_loaded_model(client, artifacts: ModelArtifacts):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "model": artifacts.metadata["model"]}


def test_options_lists_every_input_field(client):
    response = client.get("/options")
    assert response.status_code == 200
    names = [field["name"] for field in response.get_json()["fields"]]
    assert names == list(PredictionRequest.model_fields)


def test_predict_returns_classification(client, artifacts: ModelArtifacts):
    response = client.post("/predict", json=VALID_PAYLOAD)
    assert response.status_code == 200
    body = response.get_json()
    assert body["label"] in artifacts.classes
    assert body["label_pt"]
    assert 0 <= body["confidence"] <= 1
    assert round(body["confidence"], 2) == body["confidence"]


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"weight": 500}, "weight"),
        ({"height": 0.5}, "height"),
        ({"gender": "Other"}, "gender"),
        ({"transportation": "Airplane"}, "transportation"),
        ({"age": "vinte"}, "age"),
        ({"cpf": "123.456.789-00"}, "cpf"),
    ],
)
def test_predict_rejects_invalid_input(client, change, field):
    response = client.post("/predict", json={**VALID_PAYLOAD, **change})
    assert response.status_code == 422
    assert field in [error["field"] for error in response.get_json()["errors"]]


def test_predict_rejects_missing_field(client):
    payload = {key: value for key, value in VALID_PAYLOAD.items() if key != "weight"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "weight" in [error["field"] for error in response.get_json()["errors"]]


def test_predict_rejects_non_json_body(client):
    response = client.post("/predict", data="texto", content_type="text/plain")
    assert response.status_code == 422


def test_validation_errors_do_not_echo_submitted_values(client):
    response = client.post("/predict", json={**VALID_PAYLOAD, "cpf": "123.456.789-00"})
    assert "123.456.789-00" not in response.get_data(as_text=True)


def test_cors_allows_browser_requests(client):
    response = client.options(
        "/predict",
        headers={"Origin": "http://localhost:5500", "Access-Control-Request-Method": "POST"},
    )
    assert response.headers.get("Access-Control-Allow-Origin")


def test_schema_fields_match_model_columns(artifacts: ModelArtifacts):
    model_columns = set(artifacts.numeric_features) | set(artifacts.categorical_features)
    assert set(OPTIONS_BY_COLUMN) == model_columns


def test_schema_categories_match_model(artifacts: ModelArtifacts):
    """Garante que o contrato da API aceita exatamente as categorias que o modelo conhece."""
    for column, categories in artifacts.categorical_features.items():
        assert set(OPTIONS_BY_COLUMN[column].choices) == set(categories), f"Categorias divergentes em {column}"


def test_schema_ranges_cover_training_data(artifacts: ModelArtifacts):
    """Garante que a API aceita todos os valores vistos no treinamento."""
    for column, limits in artifacts.numeric_features.items():
        field = OPTIONS_BY_COLUMN[column]
        assert field.min <= limits["min"] and limits["max"] <= field.max, f"Faixa restritiva em {column}"
