import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
import pandas as pd

from pydantic import BaseModel, Field
from typing import Literal

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELO = "gemini-3.5-flash-lite"
CAMINHO_CSV = "dados/dados.csv"
CAMINHO_SAIDA = "dados/resultados_analise.json"


class AnaliseComentario(BaseModel):
    sentimento: Literal["positivo", "negativo", "neutro"]
    categoria: str = Field(description="Tipo de problema ou elogio identificado")
    resumo: str = Field(
        description="Uma frase curta descrevendo ou resumindo o ponto forte do comentario"
    )


def analisar_comentario(comentario):
    INSTRUCOES_SISTEMA = "Você é um analista de ecommerce e deve ajudar a avaliar comentarios dos usuarios"

    response = client.models.generate_content(
        model=MODELO,
        contents=comentario,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCOES_SISTEMA,
            response_mime_type="application/json",
            response_schema=AnaliseComentario,
        ),
    )

    return AnaliseComentario.model_validate_json(response.text)


def analisar_base(quantidade=1):
    dados = pd.read_csv(CAMINHO_CSV, sep=";")
    comentarios = dados[dados["Comentários"] != "-"].head(quantidade)

    resultados = []

    for indice, linha in comentarios.iterrows():
        analise = analisar_comentario(linha["Comentários"])

        resultados.append(
            {
                "regiao": linha["Região"],
                "produto": linha["Produto"],
                "nota": int(linha["Nota"]),
                "sentimento": analise.sentimento,
                "categoria": analise.categoria,
                "resumo": analise.resumo,
            }
        )
    return resultados


def main():
    resultados = analisar_base(1)
    with open(CAMINHO_SAIDA, "w", encoding="utf-8") as arquivo:
        json.dump(resultados, arquivo, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
