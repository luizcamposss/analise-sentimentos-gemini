# Análise de Sentimentos com LLM

Projeto de estudo em Python que usa a API do Gemini para analisar comentários de
clientes de um e-commerce fictício. O objetivo é praticar, em scripts pequenos,
três formas de usar um LLM: resposta em JSON, saída validada por schema e
*function calling*.

## O que cada script faz

| Script | O que acontece ao executar |
|---|---|
| `main.py` | Envia um comentário de exemplo ao modelo e imprime um JSON com sentimento, categoria e resumo. |
| `analisador_comentarios.py` | Lê comentários do CSV, valida cada resposta com um modelo Pydantic e grava o resultado em `dados/resultados_analise.json`. |
| `ferramentas.py` | Faz uma pergunta sobre a região Norte. O modelo pede a execução de uma função Python, que calcula as estatísticas com pandas, e usa o retorno para responder. |

O `main.py` também tem funções dos primeiros passos do projeto (teste de conexão,
filtro de reclamações e análise em texto livre), que não são chamadas por padrão.

## Tecnologias

- Python 3.11 ou superior (testado no 3.12)
- [`google-genai`](https://pypi.org/project/google-genai/): comunicação com a API do Gemini
- [`pandas`](https://pypi.org/project/pandas/): leitura e análise da base
- [`pydantic`](https://pypi.org/project/pydantic/): validação das respostas do modelo
- [`python-dotenv`](https://pypi.org/project/python-dotenv/): leitura da chave no arquivo `.env`

## Como rodar

Execute todos os comandos na pasta raiz do projeto, porque os caminhos dos
arquivos de dados são relativos a ela.

### 1. Criar e ativar o ambiente virtual

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

<details>
<summary>O PowerShell bloqueou a ativação?</summary>

Se aparecer *"a execução de scripts foi desabilitada neste sistema"*, rode o
comando abaixo uma única vez e tente ativar de novo:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

</details>

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar a chave da API

Crie uma chave no [Google AI Studio](https://aistudio.google.com/api-keys)
([documentação oficial](https://ai.google.dev/gemini-api/docs/api-key)) e copie o
arquivo de exemplo:

**Linux / macOS**

```bash
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

Depois, edite o `.env` com a sua chave, sem aspas e sem espaços em volta do `=`:

```
GEMINI_API_KEY=sua_chave_aqui
```

> O `.env` está no `.gitignore`. Nunca publique a sua chave.

### 4. Executar

```bash
python main.py
python analisador_comentarios.py
python ferramentas.py
```

Cada execução faz chamadas à API e consome a cota da sua chave.

O `analisador_comentarios.py` não imprime nada no terminal e sobrescreve o arquivo
de resultados. Por padrão, ele analisa só 1 comentário; para analisar mais, altere
o número em `analisar_base(1)`, na função `main()`. É feita uma chamada à API por
comentário.

## Exemplos de resultado

Conteúdo de `dados/resultados_analise.json`:

```json
[
  {
    "regiao": "Centro-Oeste",
    "produto": "Farinha de Trigo 1kg",
    "nota": 4,
    "sentimento": "positivo",
    "categoria": "Qualidade do produto",
    "resumo": "O cliente elogiou a excelente qualidade do produto."
  }
]
```

Estatísticas que `ferramentas.py` calcula e devolve ao modelo para a região Norte:

| Total de compras | Nota média | Entrega média | Taxa de reclamação |
|---|---|---|---|
| 320 | 2,88 | 7,5 dias | 18,1% |

## Base de dados

O arquivo `dados/dados.csv` usa `;` como separador e tem 1.500 compras fictícias,
das quais 450 têm comentário (as demais trazem `-` no campo). As colunas cobrem
datas de compra e envio, tempo de entrega, região, categoria, produto, forma de
pagamento, valor, reclamação, comentário e nota de 1 a 5.

## Estrutura

```
.
├── dados/
│   ├── dados.csv                  # base de compras e comentários
│   └── resultados_analise.json    # saída do analisador
├── analisador_comentarios.py      # saída estruturada com Pydantic
├── ferramentas.py                 # function calling
├── main.py                        # primeiros passos e resposta em JSON
├── .env.example                   # modelo do arquivo .env
└── requirements.txt
```
