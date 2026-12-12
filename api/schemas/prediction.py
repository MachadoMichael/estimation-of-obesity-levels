from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

YesNo = Literal["yes", "no"]
Frequency = Literal["no", "Sometimes", "Frequently", "Always"]
Transportation = Literal["Automobile", "Bike", "Motorbike", "Public_Transportation", "Walking"]


class PredictionRequest(BaseModel):
    """Dados de uma pessoa para a classificação do nível de obesidade.

    Os limites numéricos correspondem às faixas presentes no dataset de treinamento.
    O `serialization_alias` de cada campo é o nome da coluna esperada pelo modelo.
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "gender": "Female",
                "age": 26,
                "height": 1.64,
                "weight": 82,
                "family_history": "yes",
                "high_caloric_food": "yes",
                "vegetable_frequency": 2,
                "main_meals": 3,
                "snacking": "Sometimes",
                "smoker": "no",
                "water_intake": 2,
                "calorie_monitoring": "no",
                "physical_activity": 1,
                "screen_time": 1,
                "alcohol": "Sometimes",
                "transportation": "Public_Transportation",
            }
        },
    )

    gender: Literal["Female", "Male"] = Field(serialization_alias="Gender", description="Gênero")
    age: float = Field(ge=14, le=61, serialization_alias="Age", description="Idade em anos")
    height: float = Field(ge=1.45, le=1.98, serialization_alias="Height", description="Altura em metros")
    weight: float = Field(ge=39, le=173, serialization_alias="Weight", description="Peso em kg")
    family_history: YesNo = Field(
        serialization_alias="family_history_with_overweight",
        description="Possui familiar com sobrepeso",
    )
    high_caloric_food: YesNo = Field(
        serialization_alias="FAVC", description="Consome alimentos muito calóricos com frequência"
    )
    vegetable_frequency: float = Field(
        ge=1, le=3, serialization_alias="FCVC", description="Frequência de consumo de vegetais (1 a 3)"
    )
    main_meals: float = Field(
        ge=1, le=4, serialization_alias="NCP", description="Número de refeições principais por dia (1 a 4)"
    )
    snacking: Frequency = Field(serialization_alias="CAEC", description="Come entre as refeições")
    smoker: YesNo = Field(serialization_alias="SMOKE", description="É fumante")
    water_intake: float = Field(
        ge=1, le=3, serialization_alias="CH2O", description="Consumo diário de água (1 a 3)"
    )
    calorie_monitoring: YesNo = Field(serialization_alias="SCC", description="Monitora as calorias ingeridas")
    physical_activity: float = Field(
        ge=0, le=3, serialization_alias="FAF", description="Frequência de atividade física (0 a 3)"
    )
    screen_time: float = Field(
        ge=0, le=2, serialization_alias="TUE", description="Tempo de uso de dispositivos eletrônicos (0 a 2)"
    )
    alcohol: Frequency = Field(serialization_alias="CALC", description="Frequência de consumo de álcool")
    transportation: Transportation = Field(serialization_alias="MTRANS", description="Meio de transporte habitual")

    def to_model_features(self) -> dict:
        """Converte os campos para os nomes de colunas usados no treinamento do modelo."""
        return self.model_dump(by_alias=True)


class PredictionResponse(BaseModel):
    """Resultado da classificação."""

    label: str = Field(description="Classe prevista, como no dataset", examples=["Obesity_Type_I"])
    label_pt: str = Field(description="Classe prevista em português", examples=["Obesidade tipo I"])
    confidence: float = Field(ge=0, le=1, description="Confiança na classe prevista", examples=[0.93])
