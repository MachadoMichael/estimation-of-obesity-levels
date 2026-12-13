# Estimativa do Nível de Obesidade

MVP da sprint **Engenharia de Sistemas de Software Inteligentes** da pós-graduação em Engenharia de Software da PUC-Rio.

Um modelo de machine learning classifica o nível de obesidade de uma pessoa em 7 categorias, a partir de hábitos alimentares e da condição física. O modelo é treinado em um notebook, embarcado em uma API Flask e consumido por um front-end em HTML, CSS e JavaScript. Um teste automatizado impede a implantação de um modelo que não atinja os requisitos de desempenho.

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MachadoMichael/estimation-of-obesity-levels/blob/main/notebook/mvp_obesidade.ipynb)

**Vídeo de apresentação:** [YouTube](https://youtu.be/sXNj0miSvFM)

## Sumário

- [O problema e os dados](#o-problema-e-os-dados)
- [Resultados](#resultados)
- [Arquitetura](#arquitetura)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Como executar](#como-executar)
- [Testes e quality gate](#testes-e-quality-gate)
- [API](#api)
- [Segurança e privacidade](#segurança-e-privacidade)
- [Limitações](#limitações)

## O problema e os dados

A obesidade é um dos principais fatores de risco para doenças crônicas. Estimar o nível de obesidade a partir de hábitos permite uma triagem simples, sem exames, e ajuda a entender quais comportamentos se associam a cada nível.

O dataset é o [Estimation of Obesity Levels Based on Eating Habits and Physical Condition](https://archive.ics.uci.edu/dataset/544), do UCI Machine Learning Repository:

- 2.111 registros de pessoas do México, do Peru e da Colômbia, com 16 atributos e a classe alvo `NObeyesdad`.
- 7 classes: abaixo do peso, peso normal, sobrepeso I e II, obesidade I, II e III.
- 77% dos registros são sintéticos, gerados pelos autores com SMOTE para balancear as classes.

O notebook carrega os dados pela URL do CSV versionado neste repositório ([data/obesity.csv](data/obesity.csv)), o que permite executá-lo no Colab sem nenhum upload.

## Resultados

Quatro algoritmos foram comparados com pipelines, validação cruzada estratificada de 10 partições e otimização de hiperparâmetros (`GridSearchCV`), testando também a normalização e a padronização dos atributos numéricos.

| Algoritmo | F1-macro (padrão) | F1-macro (otimizado) |
|---|---|---|
| **SVM** | 0,913 | **0,963** |
| Árvore de Classificação (CART) | 0,919 | 0,936 |
| KNN | 0,852 | 0,898 |
| Naive Bayes | 0,488 | 0,633 |

O modelo escolhido foi o **SVM com kernel linear, `C=10` e padronização**. No conjunto de teste, separado antes de qualquer modelagem (holdout estratificado de 20%):

| Métrica | SVM | Regra de IMC (referência) |
|---|---|---|
| Acurácia | **0,957** | 0,909 |
| F1-macro | **0,956** | 0,908 |

Os 18 erros no teste ocorrem todos entre classes vizinhas, como sobrepeso I e II.

Um experimento sem peso e altura mostra quanto o modelo depende deles: o F1-macro no teste cai para 0,783. Ainda assim, a obesidade tipo III mantém F1 de 0,985, efeito de um viés de gênero nos dados sintéticos, discutido no notebook.

## Arquitetura

```
Notebook (Colab) ──► model.pkl + model_metadata.json + test_dataset.csv
                                     │
                                     ▼
Front-end (HTML/CSS/JS) ──HTTP──► API Flask ──► Pipeline do scikit-learn
   formulário em etapas          validação         (pré-processamento + SVM)
                                 (Pydantic)
```

- O **notebook** treina, avalia e exporta o modelo e seus metadados (versão do scikit-learn, classes, faixas dos atributos e métricas).
- A **API** carrega o modelo uma única vez, valida a entrada e devolve a classe prevista, o rótulo em português e a confiança.
- O **front-end** é um questionário em 4 etapas, que consulta a API e exibe o resultado numa escala dos 7 níveis.

## Estrutura do repositório

```
├── data/obesity.csv              # dataset original da UCI
├── notebook/mvp_obesidade.ipynb  # treinamento, avaliação e exportação do modelo
├── api/
│   ├── app.py                    # aplicação Flask e rotas
│   ├── config.py                 # caminhos dos artefatos
│   ├── model/
│   │   ├── loader.py             # carrega o modelo e verifica a versão do scikit-learn
│   │   └── predictor.py          # executa a predição
│   ├── schemas/
│   │   ├── prediction.py         # contrato de entrada e saída da predição
│   │   └── system.py             # contratos das rotas de saúde e de opções
│   ├── ml_artifacts/             # modelo exportado, metadados e conjunto de teste
│   ├── tests/
│   │   ├── test_model.py         # quality gate de desempenho
│   │   └── test_api.py           # testes de integração da API
│   └── requirements.txt
└── front/
    ├── index.html
    ├── styles.css
    └── scripts.js
```

## Como executar

**Pré-requisito:** Python 3.12.

### 1. Instalar as dependências

Na raiz do repositório:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements.txt
```

As versões são fixas e iguais às do Colab, onde o modelo foi treinado. A API se recusa a iniciar se a versão do scikit-learn for diferente da usada no treinamento.

### 2. Iniciar a API

```bash
cd api
python app.py
```

A API sobe em http://127.0.0.1:5001, e a documentação Swagger fica em http://127.0.0.1:5001/openapi/swagger. A porta 5000 não é usada porque, no macOS, ela pertence ao AirPlay.

### 3. Abrir o front-end

Em outro terminal, na raiz do repositório:

```bash
python3 -m http.server 5500 --directory front
```

Depois, acesse http://127.0.0.1:5500. O status no topo da página indica se a API está conectada.

### Notebook

O notebook pode ser executado no Colab pelo botão no início deste README, com **Runtime → Run all**. Nenhum arquivo precisa ser enviado: os dados são carregados pela URL.

## Testes e quality gate

Com o ambiente ativado, dentro de `api/`:

```bash
pytest
```

São 23 testes, em dois arquivos:

- **[test_model.py](api/tests/test_model.py): quality gate.** Avalia o modelo no conjunto de teste exportado pelo notebook e falha se ele não atingir:
  - acurácia ≥ 0,90;
  - F1-macro ≥ 0,88;
  - recall ≥ 0,80 em **cada** classe;
  - desempenho superior à regra simples de IMC.
- **[test_api.py](api/tests/test_api.py): integração.** Cobre as rotas, a rejeição de entradas inválidas e a coerência entre o contrato da API e o modelo: mesmos campos, mesmas categorias e faixas que cobrem os dados de treino.

Para avaliar um **modelo candidato** antes de substituir o atual, basta apontar a variável `MODEL_PATH` para ele:

```bash
MODEL_PATH=caminho/do/candidato.pkl pytest tests/test_model.py
```

Se o candidato não atingir os limites, o pytest termina com código de saída 1, o que interrompe um pipeline de implantação.

## API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Redireciona para a documentação Swagger |
| GET | `/health` | Estado da API e algoritmo do modelo carregado |
| GET | `/options` | Campos aceitos na predição, com faixas e opções válidas |
| POST | `/predict` | Classifica o nível de obesidade |

Exemplo:

```bash
curl -X POST http://127.0.0.1:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"gender": "Female", "age": 26, "height": 1.64, "weight": 82,
       "family_history": "yes", "high_caloric_food": "yes", "vegetable_frequency": 2,
       "main_meals": 3, "snacking": "Sometimes", "smoker": "no", "water_intake": 2,
       "calorie_monitoring": "no", "physical_activity": 1, "screen_time": 1,
       "alcohol": "Sometimes", "transportation": "Public_Transportation"}'
```

```json
{"confidence": 0.93, "label": "Obesity_Type_I", "label_pt": "Obesidade tipo I"}
```

Uma entrada inválida devolve o status 422, com o campo e o motivo de cada erro.

## Segurança e privacidade

Dados de saúde são **dados pessoais sensíveis** pela LGPD (Lei nº 13.709/2018, art. 5º, II). As medidas adotadas, discutidas na seção 12 do notebook:

- **Minimização:** a API aceita apenas os 16 campos usados pelo modelo e rejeita qualquer campo extra, como nome ou CPF.
- **Nenhum armazenamento:** os dados enviados não são gravados em banco de dados nem em arquivo.
- **Respostas enxutas:** as mensagens de erro informam o campo e o motivo, sem devolver os valores enviados.
- **Confiança arredondada:** a API devolve só a probabilidade da classe prevista, com 2 casas decimais, o que dificulta ataques que tentam inferir dados de treinamento a partir das respostas.
- **Anonimização do dataset:** combinando apenas gênero, idade, altura e peso, 2.067 dos 2.087 registros são únicos e poderiam identificar uma pessoa. O notebook mostra que generalizar esses atributos em faixas reduz os registros únicos para 5.

## Limitações

- O modelo foi treinado com dados de três países da América Latina, em sua maioria sintéticos. Ele não substitui uma avaliação médica.
- A API aceita apenas valores dentro das faixas vistas no treinamento, como idade entre 14 e 61 anos.
- O desempenho depende fortemente de peso e altura, que já definem o IMC.
