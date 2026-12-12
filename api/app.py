from flask import Response, jsonify, redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag
from pydantic import ValidationError

from model.loader import get_artifacts
from model.predictor import Predictor
from schemas.prediction import PredictionRequest, PredictionResponse
from schemas.system import HealthResponse, OptionsResponse, build_form_options

INFO = Info(
    title="API de Classificação do Nível de Obesidade",
    version="1.0.0",
    description="Classifica o nível de obesidade a partir de hábitos alimentares e da condição física. "
    "Os dados enviados não são armazenados.",
)

system_tag = Tag(name="Sistema", description="Estado da API e campos aceitos")
prediction_tag = Tag(name="Predição", description="Classificação do nível de obesidade")


def validation_error_response(error: ValidationError) -> Response:
    """Informa o campo e o motivo de cada erro, sem devolver os valores enviados."""
    details = [
        {"field": ".".join(str(part) for part in item["loc"]), "message": item["msg"]}
        for item in error.errors()
    ]
    response = jsonify(message="Dados inválidos.", errors=details)
    response.status_code = 422
    return response


def create_app() -> OpenAPI:
    """Cria a aplicação com o modelo carregado e as rotas registradas."""
    app = OpenAPI(__name__, info=INFO, validation_error_callback=validation_error_response)
    CORS(app)

    artifacts = get_artifacts()
    predictor = Predictor(artifacts)
    form_options = build_form_options()

    @app.get("/", doc_ui=False)
    def home():
        return redirect("/openapi/swagger")

    @app.get("/health", tags=[system_tag], responses={200: HealthResponse})
    def health():
        """Verifica se a API está no ar e qual modelo está carregado."""
        return HealthResponse(status="ok", model=artifacts.metadata["model"]).model_dump()

    @app.get("/options", tags=[system_tag], responses={200: OptionsResponse})
    def options():
        """Lista os campos aceitos na predição, com faixas e opções válidas."""
        return form_options.model_dump()

    @app.post("/predict", tags=[prediction_tag], responses={200: PredictionResponse})
    def predict(body: PredictionRequest):
        """Classifica o nível de obesidade de uma pessoa."""
        return predictor.predict(body).model_dump()

    @app.errorhandler(500)
    def internal_error(_error):
        return {"message": "Erro interno ao processar a requisição."}, 500

    return app


app = create_app()

if __name__ == "__main__":
    # A porta 5000 é ocupada pelo AirPlay no macOS
    app.run(port=5001)
