import os
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELO = "gemini-3.5-flash-lite"
PERGUNTA = "Qual é a nota média das compras da região Norte na nossa base?"
CAMINHO_CSV = "dados/dados.csv"

FERRAMENTAS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="estatisticas_por_regiao",
                description="Retorna as estatisticas de venda de uma regiao do e-commerce",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "regiao": types.Schema(
                            type=types.Type.STRING,
                            description="Região: Norte, Nordeste, Centro-Oeste, Sudeste ou Sul",
                        )
                    },
                    required=["regiao"],
                ),
            )
        ]
    )
]


def estatisticas_por_regiao(regiao):
    dados = pd.read_csv(CAMINHO_CSV, sep=";")
    regiao_dados = dados[dados["Região"] == regiao]

    if regiao_dados.empty:
        return {"erro": f"Região '{regiao}' não encontrada"}

    return {
        "regiao": regiao,
        "total_compras": len(regiao_dados),
        "notas_medias": round(regiao_dados["Nota"].mean(), 2),
        "entrega_media_dias": round(regiao_dados["Tempo Entrega (dias)"].mean(), 1),
        "taxa_reclamacao": round((regiao_dados["Reclamação"] == "Sim").mean() * 100, 1),
    }


def analisar_estatistica(pergunta):
    INSTRUCOES_SISTEMA = "Você é um analista de e-commerce, use as ferramentas para consultar as estatísticas solicitadas"

    conversa = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=pergunta),
            ],
        )
    ]

    response = client.models.generate_content(
        model=MODELO,
        contents=conversa,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCOES_SISTEMA, tools=FERRAMENTAS
        ),
    )

    conversa.append(response.candidates[0].content)

    partes_resposta = []

    for part in response.candidates[0].content.parts:
        if part.function_call:
            argumentos = part.function_call.args
            nome_funcao = part.function_call.name

            print(f"O modelo pediu: {nome_funcao}({argumentos})")

            if nome_funcao == "estatisticas_por_regiao":
                resultado = estatisticas_por_regiao(**argumentos)

            print("Resultado da ferramenta: ")
            print(resultado)

            parte = types.Part.from_function_response(
                name=nome_funcao,
                response={"resultado": resultado},
            )

            partes_resposta.append(parte)

    if partes_resposta:
        conversa.append(
            types.Content(role="user", parts=partes_resposta),
        )

        resposta_final = client.models.generate_content(
            model=MODELO,
            contents=conversa,
            config=types.GenerateContentConfig(
                system_instruction=INSTRUCOES_SISTEMA, tools=FERRAMENTAS
            ),
        )

        return resposta_final.text

    return response.text


def main():
    pergunta = "Como está a região Norte? Quais os principais problemas?"
    print(analisar_estatistica(pergunta))


if __name__ == "__main__":
    main()
