"""
schemas.py — Modelos Pydantic para Structured Output (Aula 09)
Cada etapa do chain tem um schema de validação.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class ClassificacaoSchema(BaseModel):
    """Schema da Etapa 1 — Classificação da solicitação."""
    tipo: str = Field(
        description="Tipo da solicitação: reclamacao | duvida | elogio | sugestao"
    )
    urgencia: str = Field(
        description="Nível de urgência: alta | media | baixa"
    )
    tema: str = Field(
        description="Tema principal da solicitação"
    )


class ProcessamentoSchema(BaseModel):
    """Schema da Etapa 2 — Processamento condicional."""
    dados_extraidos: Dict[str, Any] = Field(
        description="Dados extraídos conforme o tipo da solicitação"
    )
    analise: str = Field(
        description="Análise detalhada da solicitação"
    )
    sentimento: Optional[str] = Field(
        default=None,
        description="Sentimento detectado: positivo | negativo | neutro"
    )


class RespostaSchema(BaseModel):
    """Schema da Etapa 3 — Resposta final formatada."""
    resposta: str = Field(
        description="Texto da resposta ao cliente"
    )
    confianca: str = Field(
        description="Nível de confiança: alta | media | baixa"
    )
    acao_sugerida: str = Field(
        description="Próxima ação recomendada"
    )
