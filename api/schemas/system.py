from typing import Literal, get_args

from annotated_types import Ge, Le
from pydantic import BaseModel, Field

from schemas.prediction import PredictionRequest


class HealthResponse(BaseModel):
    """Estado da API e do modelo carregado."""

    status: Literal["ok"] = Field(description="A API está no ar")
    model: str = Field(description="Algoritmo do modelo carregado", examples=["SVM"])


class FormField(BaseModel):
    """Descrição de um campo de entrada, usada pelo front-end para aplicar as faixas aceitas."""

    name: str = Field(examples=["weight"])
    description: str = Field(examples=["Peso em kg"])
    type: Literal["number", "choice"]
    choices: list[str] | None = Field(default=None, description="Opções válidas, para campos de escolha")
    min: float | None = Field(default=None, description="Valor mínimo, para campos numéricos")
    max: float | None = Field(default=None, description="Valor máximo, para campos numéricos")


class OptionsResponse(BaseModel):
    """Campos aceitos pelo endpoint de predição."""

    fields: list[FormField]


def build_form_options() -> OptionsResponse:
    """Gera a descrição dos campos a partir do próprio contrato de entrada, que é a fonte única das regras."""
    fields = []
    for name, field in PredictionRequest.model_fields.items():
        choices = list(get_args(field.annotation))
        fields.append(
            FormField(
                name=name,
                description=field.description,
                type="choice" if choices else "number",
                choices=choices or None,
                min=next((rule.ge for rule in field.metadata if isinstance(rule, Ge)), None),
                max=next((rule.le for rule in field.metadata if isinstance(rule, Le)), None),
            )
        )
    return OptionsResponse(fields=fields)
