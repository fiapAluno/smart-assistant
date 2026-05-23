"""
chain.py — Pipeline Multi-Etapa com Lógica Condicional (Aula 09)
Implementa AssistantChain com 3 etapas: classificar → processar → responder.
A etapa 2 VARIA conforme o resultado da etapa 1 (chain condicional).
"""

import json
from .llm_client import OllamaClient
from .schemas import ClassificacaoSchema, ProcessamentoSchema, RespostaSchema
from .prompts import PromptManager
from .guardrails import GuardrailSystem


class AssistantChain:
    """Pipeline de 3 etapas com chaining condicional."""

    def __init__(self, client: OllamaClient = None):
        self.client = client or OllamaClient()
        self.prompts = PromptManager()
        self.guardrails = GuardrailSystem()

    def _extrair_json(self, texto: str) -> dict:
        """Extrai e parseia JSON de uma resposta do LLM."""
        # Tenta encontrar JSON na resposta
        start = texto.find("{")
        end = texto.rfind("}") + 1
        if start == -1 or end == 0:
            raise ValueError(f"Nenhum JSON encontrado na resposta: {texto[:200]}")
        json_str = texto[start:end]
        return json.loads(json_str)

    def etapa1_classificar(self, input_usuario: str) -> ClassificacaoSchema:
        """
        Etapa 1: Classifica a solicitação do usuário.
        Retorna tipo, urgência e tema validados com Pydantic.
        """
        system_prompt = self.guardrails.get_system_prompt()
        user_prompt = self.prompts.get_prompt_classificar(input_usuario)

        resposta_llm = self.client.chat(system_prompt, user_prompt)
        dados = self._extrair_json(resposta_llm)

        # Normalizar tipo
        tipo = dados.get("tipo", "duvida").lower().strip()
        tipos_validos = ["reclamacao", "duvida", "elogio", "sugestao"]
        if tipo not in tipos_validos:
            # Tentar mapear variações comuns
            mapeamento = {
                "reclamação": "reclamacao", "dúvida": "duvida",
                "sugestão": "sugestao", "pergunta": "duvida",
                "problema": "reclamacao", "feedback": "elogio",
            }
            tipo = mapeamento.get(tipo, "duvida")
        dados["tipo"] = tipo

        # Normalizar urgência
        urgencia = dados.get("urgencia", "media").lower().strip()
        if urgencia not in ["alta", "media", "baixa"]:
            dados["urgencia"] = "media"

        return ClassificacaoSchema(**dados)

    def etapa2_processar(
        self, classificacao: ClassificacaoSchema, input_usuario: str
    ) -> ProcessamentoSchema:
        """
        Etapa 2: Processa conforme o tipo (CONDICIONAL).
        - reclamacao → extrai produto + defeito
        - duvida → gera resposta informativa
        - elogio → registra agradecimento
        - sugestao → analisa viabilidade
        """
        classificacao_json = classificacao.model_dump_json()
        system_prompt = self.guardrails.get_system_prompt()
        user_prompt = self.prompts.get_prompt_processar(
            tipo=classificacao.tipo,
            classificacao_json=classificacao_json,
            input_usuario=input_usuario,
        )

        resposta_llm = self.client.chat(system_prompt, user_prompt)
        dados = self._extrair_json(resposta_llm)

        return ProcessamentoSchema(**dados)

    def etapa3_responder(
        self, processamento: ProcessamentoSchema, tipo: str
    ) -> RespostaSchema:
        """
        Etapa 3: Gera resposta final formatada com Recipe Pattern.
        """
        processamento_json = processamento.model_dump_json()
        system_prompt = self.guardrails.get_system_prompt()
        user_prompt = self.prompts.get_prompt_responder(
            processamento_json=processamento_json,
            tipo=tipo,
        )

        resposta_llm = self.client.chat(system_prompt, user_prompt)
        dados = self._extrair_json(resposta_llm)

        # Normalizar confiança
        confianca = dados.get("confianca", "media").lower().strip()
        if confianca not in ["alta", "media", "baixa"]:
            dados["confianca"] = "media"

        return RespostaSchema(**dados)

    def executar_pipeline(self, input_usuario: str) -> dict:
        """
        Executa o pipeline completo: input → guard → chain 3 etapas → guard → output.
        Retorna dicionário com resultado ou erro.
        """
        # ---- Input Guard ----
        is_safe, motivo = self.guardrails.validar_input(input_usuario)
        if not is_safe:
            return {
                "status": "bloqueado",
                "motivo": motivo,
                "etapa": "input_guard",
            }

        try:
            # ---- Etapa 1: Classificar ----
            classificacao = self.etapa1_classificar(input_usuario)

            # ---- Etapa 2: Processar (condicional) ----
            processamento = self.etapa2_processar(classificacao, input_usuario)

            # ---- Etapa 3: Responder ----
            resposta = self.etapa3_responder(processamento, classificacao.tipo)

            # ---- Output Guard ----
            output_json = resposta.model_dump_json()
            is_safe_out, motivo_out = self.guardrails.validar_output(output_json)
            if not is_safe_out:
                return {
                    "status": "bloqueado",
                    "motivo": motivo_out,
                    "etapa": "output_guard",
                }

            return {
                "status": "sucesso",
                "classificacao": classificacao.model_dump(),
                "processamento": processamento.model_dump(),
                "resposta": resposta.model_dump(),
                "tokens": self.client.get_total_tokens(),
            }

        except (ValueError, json.JSONDecodeError, Exception) as e:
            return {
                "status": "erro",
                "motivo": str(e),
                "etapa": "pipeline",
            }
