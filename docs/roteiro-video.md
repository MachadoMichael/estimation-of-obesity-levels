# Roteiro do vídeo (até 3 minutos)

Gravação da tela inteira no Action View, com câmera e microfone. As falas somam cerca de 420 palavras, perto de 2min50s num ritmo calmo. São uma base: diga com as suas palavras.

## Antes de gravar

1. **API e front-end:** já estão rodando. Confira:
   - API: http://127.0.0.1:5001/health deve responder `{"model":"SVM","status":"ok"}`.
   - Front: http://localhost:5500 (use `localhost`, não `127.0.0.1`; o navegador guardou uma versão antiga do CSS no outro endereço).

   Se precisar subir de novo, use um terminal para cada:

   ```bash
   cd ~/Workspace/apps/eol/api && source ../.venv/bin/activate && python app.py
   ```

   ```bash
   cd ~/Workspace/apps/eol && python3 -m http.server 5500 --bind 127.0.0.1 --directory front
   ```

2. **Abas no navegador, nesta ordem:**
   1. Repositório no GitHub: https://github.com/MachadoMichael/estimation-of-obesity-levels
   2. Notebook no Colab, já executado (Runtime → Run all), rolado até o topo.
   3. Front-end: http://localhost:5500, com o formulário vazio (recarregue com Cmd+Shift+R).
   4. Swagger: http://127.0.0.1:5001/openapi/swagger

3. **Terminal:** o pytest não está instalado no Mac de forma global. Ele fica no ambiente virtual do projeto, a pasta `.venv` na raiz do repositório. Os testes rodam de dentro da pasta `api/`. Abra um terminal e rode:

   ```bash
   cd ~/Workspace/apps/eol/api && source ../.venv/bin/activate && clear
   ```

   O início da linha passa a mostrar `(.venv)`, e o comando `pytest` passa a existir. Confira com `which pytest`: deve apontar para `.../eol/.venv/bin/pytest`.

   O modelo ruim da demonstração já existe em `/tmp/candidato_ruim.pkl` (um Naive Bayes simples). Se o Mac reiniciar, ele some; peça para recriar.

4. **Tela:** zoom do navegador e do terminal em 125% ou mais (Cmd +), "Não perturbe" ativado, abas que não serão usadas fechadas.

5. **Action View:** na barra de gravação, escolha **Main**, ligue a **câmera** e o **microfone** (escolha cada um na setinha ao lado) e deixe o **áudio do sistema** desligado. Clique em **Record**.

## Roteiro

### 1. Abertura (0:00–0:15)

**Tela:** README no GitHub.

> "Olá! Este é o meu MVP de Engenharia de Sistemas de Software Inteligentes: um sistema que estima o nível de obesidade de uma pessoa em sete categorias, a partir dos hábitos alimentares e da condição física. Os dados são do repositório da UCI: 2.111 registros de pessoas do México, do Peru e da Colômbia."

### 2. Notebook (0:15–1:05)

**Tela:** notebook no Colab. Role devagar e fale como quem conta o que descobriu, não como quem lê a tela. A ideia é uma pequena história: uma dúvida, uma surpresa e o que você fez com ela.

| Momento | Onde parar | Fala |
|---|---|---|
| 0:15 | Seção 3, carga dos dados | "O notebook roda no Colab e baixa os dados direto da internet. Logo de cara, encontrei 24 linhas repetidas e tirei, para o modelo não ser testado com algo que já viu." |
| 0:25 | Seção 5.5, gráfico do "efeito IMC" | "Aqui veio a primeira surpresa. As classes foram definidas pelo IMC, então uma conta simples de peso dividido pela altura ao quadrado já acerta 91% dos casos. Aí a pergunta mudou: será que o machine learning vale a pena?" |
| 0:38 | Seção 7.4, tabela da otimização | "Separei 20% dos dados para o teste final e coloquei quatro algoritmos para competir, com pipelines e validação cruzada. Um detalhe que me chamou atenção: o SVM saltou de 55% para 91% só por padronizar os dados." |
| 0:50 | Seção 8, matriz de confusão | "No fim, o SVM acertou 400 de 418 pessoas que nunca tinha visto: 95,7%, cinco pontos acima da regra do IMC. E o que mais gostei: quando erra, ele erra por pouco, sempre para a classe vizinha." |
| 1:00 | Seção 10, exportação | "Esse modelo é exportado e vai para a aplicação." |

Se quiser um gancho extra (e houver tempo), na seção 9: "Sem peso e altura, só com os hábitos, o modelo ainda acerta 79%. Ou seja, o estilo de vida conta."

### 3. Aplicação (1:05–1:45)

**Tela:** front-end.

> "Uma API Flask carrega esse modelo e valida cada entrada. O front-end é um questionário em etapas."

Preencha enquanto fala:

| Etapa | Valores |
|---|---|
| Dados pessoais | Feminino, 26, 1.64, 82, Sim |
| Hábitos alimentares | Sim, Às vezes, Três, Às vezes, Entre 1 e 2 litros, Não, Às vezes |
| Condição física | Não, 1 ou 2 dias por semana, De 3 a 5 horas, Transporte público |

> "São três etapas curtas, e o indicador no topo permite voltar e revisar."

Clique em "Estimar nível de obesidade".

> "O resultado: obesidade tipo I, com 93% de confiança, mostrado numa escala dos sete níveis de peso."

Troque para a aba do Swagger por 2 ou 3 segundos.

> "A API também é documentada com Swagger."

### 4. Teste automatizado (1:45–2:20)

**Tela:** terminal, na pasta `~/Workspace/apps/eol/api`, com `(.venv)` no início da linha.

> "Para que um modelo ruim não chegue à produção, criei um quality gate com PyTest. Ele exige acurácia de pelo menos 90%, F1 de 88%, recall de 80% em cada classe, e que o modelo supere a regra de IMC."

```bash
pytest tests/test_model.py
```

> "O modelo atual passa nos seis testes."

```bash
MODEL_PATH=/tmp/candidato_ruim.pkl pytest tests/test_model.py
```

> "Agora, um Naive Bayes simples como candidato: ele é reprovado em quatro testes, e o pytest termina com erro, o que bloqueia a implantação."

### 5. Segurança (2:20–2:45)

**Tela:** seção 12 do notebook.

> "Dados de saúde são sensíveis pela LGPD. A API aceita só os campos do modelo, rejeita campos extras como CPF, não armazena nada e não devolve os valores enviados nas mensagens de erro. No notebook, mostro que gênero, idade, altura e peso identificam 99% dos registros, e que agrupar esses valores em faixas quase elimina os registros únicos."

### 6. Encerramento (2:45–2:55)

**Tela:** README no GitHub.

> "O código, o notebook e as instruções para executar estão neste repositório. Obrigado!"

## Depois de gravar

1. Confira se o vídeo tem no máximo 3 minutos.
2. Publique no YouTube como **não listado** (ou no Google Drive, com acesso por link).
3. No README, troque `_link a ser adicionado_` pelo link do vídeo e faça o commit.
