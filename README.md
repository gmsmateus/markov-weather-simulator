# Markov Weather Simulator 2.0

Simulador de condições climáticas utilizando Cadeias de Markov, desenvolvido em Python a partir de dados meteorológicos reais do município de Juiz de Fora (MG).

## Objetivo

Desenvolver uma aplicação prática que utilize Cadeias de Markov para analisar transições entre condições climáticas e simular possíveis cenários de precipitação ao longo de determinados períodos.

O projeto utiliza registros históricos do Instituto Nacional de Meteorologia (INMET) para calcular probabilidades de transição entre estados climáticos.

## Fonte dos dados

Os dados utilizados são provenientes da estação meteorológica automática A518, localizada em Juiz de Fora, Minas Gerais.

- Instituição: INMET
- Estação: A518
- Período analisado: 01/12/2025 a 01/12/2026
- Registros diários: 366

Arquivo utilizado: `data/dados_A518_D_2025-12-01_2026-12-01.csv`

## Estados climáticos

A precipitação diária é classificada em três estados:

| Estado | Critério |
|---|---|
| Sem chuva | Precipitação igual a 0 mm |
| Chuva moderada | Precipitação maior que 0 e menor ou igual a 10 mm |
| Chuva intensa | Precipitação maior que 10 mm |

Os limites de classificação foram definidos para este projeto.

## Funcionamento da Cadeia de Markov

O simulador utiliza uma matriz de transição calculada a partir dos registros históricos.

Cada elemento da matriz representa a probabilidade de um determinado estado climático ser seguido por outro estado no dia seguinte.

A probabilidade é calculada pela razão entre a quantidade de transições observadas e o total de transições originadas no estado atual.

O modelo considera que o próximo estado depende apenas do estado climático atual, conforme a propriedade de Markov.

## Funcionalidades

- Carregamento de dados meteorológicos reais do INMET.
- Classificação dos registros em três estados climáticos.
- Contagem das transições entre dias consecutivos.
- Cálculo da matriz de probabilidades de transição.
- Cálculo da distribuição estacionária.
- Simulação de períodos de 7, 15 ou 30 dias.
- Execução de múltiplas simulações, com até 1.000 repetições.
- Cálculo de estatísticas médias das simulações.
- Comparação entre distribuição histórica e simulada.
- Comparação dos resultados a partir de diferentes estados iniciais.
- Geração de gráficos e mapas de calor (heatmaps).
- Testes automatizados das principais funcionalidades.

## Tecnologias utilizadas

- Python 3
- Matplotlib
- Git
- GitHub
- Visual Studio Code

## Estrutura do projeto

```text
markov-weather-simulator/
├── data/
│   └── dados_A518_D_2025-12-01_2026-12-01.csv
├── results/
│   └── gráficos gerados pelo simulador
├── src/
│   ├── markov.py
│   ├── data_processing.py
│   ├── markov_analysis.py
│   └── simulation.py
├── tests/
│   ├── test_data_processing.py
│   ├── test_markov_analysis.py
│   └── test_simulation.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Instalação

Clone o repositório:

```bash
git clone https://github.com/gmsmateus/markov-weather-simulator.git
```

Entre na pasta do projeto:

```bash
cd markov-weather-simulator
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Execução

Para iniciar o simulador:

```bash
python src/simulation.py
```

O programa solicitará:

1. O estado climático inicial.
2. A quantidade de dias por simulação.
3. A quantidade de simulações desejadas.

Os resultados serão apresentados no terminal e os gráficos serão salvos na pasta `results/`.

Para executar a análise da matriz de Markov e da distribuição estacionária:

```bash
python src/markov_analysis.py
```

## Testes automatizados

O projeto utiliza o módulo `unittest` para verificar o funcionamento das principais funcionalidades.

Para executar todos os testes:

```bash
python -m unittest discover -s tests -v
```

## Limitações

O modelo utiliza um período histórico de aproximadamente um ano. Portanto, os resultados representam simulações probabilísticas baseadas na amostra disponível, não previsões meteorológicas profissionais.

As probabilidades podem variar conforme o período histórico utilizado e a quantidade de registros disponíveis.

## Contexto acadêmico

Projeto prático desenvolvido individualmente para a disciplina de Linguagens Formais e Autômatos, do curso de Ciência da Computação da Universidade Federal de Juiz de Fora (UFJF).

O trabalho explora a aplicação de Cadeias de Markov na modelagem e simulação de fenômenos reais.