"""
llm_client.py — Conexão com Ollama API (modelo gpt-oss:120b)
Gerencia chamadas à API local do Ollama, contagem de tokens e retry.
"""

import os
import json
import requests
import tiktoken
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b")


class OllamaClient:
    """Cliente para comunicação com a API do Ollama."""

    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or OLLAMA_BASE_URL
        self.model = model or OLLAMA_MODEL
        self.endpoint = f"{self.base_url}/api/chat"
        # tiktoken para contagem de tokens (usa cl100k_base como aproximação)
        self.encoder = tiktoken.get_encoding("cl100k_base")
        self.historico_tokens = []

    def contar_tokens(self, texto: str) -> int:
        """Conta tokens de um texto usando tiktoken."""
        return len(self.encoder.encode(texto))

    def chat(self, system_prompt: str, user_message: str, max_retries: int = 2) -> str:
        """
        Envia mensagem ao modelo via Ollama API.
        Retorna o texto da resposta.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        tokens_input = self.contar_tokens(system_prompt + user_message)

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 1024,
            },
        }

        last_error = None
        for attempt in range(max_retries + 1):
            try:
                response = requests.post(
                    self.endpoint,
                    json=payload,
                    timeout=120,
                )
                response.raise_for_status()
                data = response.json()
                resposta_texto = data["message"]["content"]
                tokens_output = self.contar_tokens(resposta_texto)

                self.historico_tokens.append({
                    "tokens_input": tokens_input,
                    "tokens_output": tokens_output,
                    "tokens_total": tokens_input + tokens_output,
                })

                return resposta_texto

            except (requests.RequestException, KeyError, json.JSONDecodeError) as e:
                last_error = e
                if attempt < max_retries:
                    continue

        raise ConnectionError(
            f"Falha ao conectar com Ollama após {max_retries + 1} tentativas: {last_error}"
        )

    def get_total_tokens(self) -> dict:
        """Retorna estatísticas de uso de tokens."""
        if not self.historico_tokens:
            return {"total_input": 0, "total_output": 0, "total": 0, "chamadas": 0}
        return {
            "total_input": sum(h["tokens_input"] for h in self.historico_tokens),
            "total_output": sum(h["tokens_output"] for h in self.historico_tokens),
            "total": sum(h["tokens_total"] for h in self.historico_tokens),
            "chamadas": len(self.historico_tokens),
        }
