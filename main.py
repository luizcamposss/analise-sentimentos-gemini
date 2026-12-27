import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import pandas as pd
import json

load_dotenv()
MODELO = "gemini-3.5-flash-lite"
CAMINHO_CSV = "dados/dados.csv"

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def testar_conexao():
    response = client.models.generate_content(
        model=MODELO,
        contents="Responda apenas com: conexão realizada com sucesso!",
    )
    return response.text


def carregar_reclamacoes():
    dados = pd.read_csv(CAMINHO_CSV, sep=";")
    return dados[(dados["Reclamação"] == "Sim") & (dados["Comentários"] != "-")]


def analisar_comentario(produto, comentario, detalhamento="low"):

    INSTRUCAO_SISTEMA = f"""
    Você é um assistente de atendimento de um e-commerce.

    Classifique o sentimento do comentário.

    Produto: {produto}\nReclamação: {comentario}

    Nível de detalhamento: {detalhamento}

    Se for low, seja breve e objetivo.
    Se for high, seja detalhado e explique sua classificação.
    """

    response = client.models.generate_content(
        model=MODELO,
        contents=comentario,
        config=types.GenerateContentConfig(system_instruction=INSTRUCAO_SISTEMA),
    )

    return response.text


def analisar_comentario_estruturado(comentario):
    INSTRUCAO_SISTEMA = (
        "Você é um analista de e-commerce e deve avaliar os comentários dos clientes"
        "Retorne um JSON com os campos: "
        "{"
        '"sentimento": (positivo, negativo ou neutro)'
        '"categoria": (o tipo do problema ou elogio)'
        '"resumo": (uma frase falando do problema)'
        "}"
    )

    response = client.models.generate_content(
        model=MODELO,
        contents=comentario,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCAO_SISTEMA,
            response_mime_type="application/json",
        ),
    )

    return json.loads(response.text)


def main():
    comentario = "Produto danificado e a entrega ainda atrasou!!!"
    resultado = analisar_comentario_estruturado(comentario)
    print(resultado)


if __name__ == "__main__":
    main()
