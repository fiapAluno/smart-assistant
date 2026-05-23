"""
prompts.py — Frameworks Profissionais de Prompt Engineering (Aula 11)
Implementa Persona Pattern + Template Pattern + Recipe Pattern.
"""


class PromptManager:
    """Gerencia prompts com frameworks profissionais aplicados."""

    # ---- PERSONA PATTERN ----
    PERSONA = (
        "Você é a Ana, analista sênior de experiência do cliente da TechStore, "
        "com 12 anos de experiência em suporte técnico de eletrônicos e informática. "
        "Você é empática, objetiva e sempre busca resolver o problema do cliente no "
        "primeiro contato. Seu tom é profissional mas acolhedor. "
        "Você conhece todos os produtos da TechStore: notebooks, smartphones, "
        "tablets, acessórios, periféricos e eletrodomésticos inteligentes."
    )

    # ---- TEMPLATE PATTERN (placeholders dinâmicos) ----
    TEMPLATE_CLASSIFICAR = """<instrucoes>
Analise a mensagem do cliente e classifique-a.

<mensagem_cliente>
{input_usuario}
</mensagem_cliente>

Responda APENAS com JSON válido no seguinte formato, sem texto adicional:
{{
    "tipo": "reclamacao | duvida | elogio | sugestao",
    "urgencia": "alta | media | baixa",
    "tema": "tema principal identificado"
}}

REGRAS DE CLASSIFICAÇÃO:
- reclamacao: cliente relata problema, defeito, insatisfação
- duvida: cliente pergunta sobre produto, prazo, procedimento
- elogio: cliente elogia atendimento, produto ou serviço
- sugestao: cliente sugere melhoria ou nova funcionalidade

REGRAS DE URGÊNCIA:
- alta: produto com defeito, pedido extraviado, cobrança indevida
- media: atraso na entrega, dúvida sobre garantia
- baixa: dúvida geral, elogio, sugestão
</instrucoes>"""

    TEMPLATE_PROCESSAR_RECLAMACAO = """<instrucoes>
O cliente fez uma RECLAMAÇÃO. Extraia os dados do problema.

<classificacao>
{classificacao_json}
</classificacao>

<mensagem_original>
{input_usuario}
</mensagem_original>

Responda APENAS com JSON válido:
{{
    "dados_extraidos": {{
        "produto_mencionado": "nome do produto ou 'não especificado'",
        "problema_relatado": "descrição objetiva do problema",
        "impacto_cliente": "como isso afetou o cliente"
    }},
    "analise": "análise técnica breve do problema",
    "sentimento": "negativo"
}}
</instrucoes>"""

    TEMPLATE_PROCESSAR_DUVIDA = """<instrucoes>
O cliente tem uma DÚVIDA. Gere uma resposta informativa.

<classificacao>
{classificacao_json}
</classificacao>

<mensagem_original>
{input_usuario}
</mensagem_original>

Responda APENAS com JSON válido:
{{
    "dados_extraidos": {{
        "pergunta_identificada": "a dúvida principal do cliente",
        "categoria_duvida": "produto | entrega | garantia | pagamento | outro",
        "informacao_necessaria": "que informação o cliente precisa"
    }},
    "analise": "resposta informativa à dúvida do cliente",
    "sentimento": "neutro"
}}
</instrucoes>"""

    TEMPLATE_PROCESSAR_ELOGIO = """<instrucoes>
O cliente fez um ELOGIO. Agradeça e registre.

<classificacao>
{classificacao_json}
</classificacao>

<mensagem_original>
{input_usuario}
</mensagem_original>

Responda APENAS com JSON válido:
{{
    "dados_extraidos": {{
        "aspecto_elogiado": "o que o cliente elogiou",
        "departamento_relacionado": "atendimento | produto | entrega | outro"
    }},
    "analise": "registro do feedback positivo para a equipe",
    "sentimento": "positivo"
}}
</instrucoes>"""

    TEMPLATE_PROCESSAR_SUGESTAO = """<instrucoes>
O cliente fez uma SUGESTÃO. Registre e analise a viabilidade.

<classificacao>
{classificacao_json}
</classificacao>

<mensagem_original>
{input_usuario}
</mensagem_original>

Responda APENAS com JSON válido:
{{
    "dados_extraidos": {{
        "sugestao_descrita": "descrição da sugestão",
        "area_impactada": "área que seria beneficiada"
    }},
    "analise": "análise breve de viabilidade e impacto da sugestão",
    "sentimento": "neutro"
}}
</instrucoes>"""

    # ---- RECIPE PATTERN (etapa 3) ----
    TEMPLATE_RESPONDER = """<instrucoes>
Para gerar a resposta final ao cliente, SEMPRE siga esta receita:

1. ENTENDA: releia a análise e os dados extraídos
2. PERSONALIZE: use o nome do problema/dúvida/elogio específico
3. RESOLVA: ofereça solução concreta ou informação clara
4. AÇÃO: indique o próximo passo para o cliente

<processamento>
{processamento_json}
</processamento>

<tipo_solicitacao>
{tipo}
</tipo_solicitacao>

Responda APENAS com JSON válido:
{{
    "resposta": "resposta empática e resolutiva ao cliente (2-4 frases)",
    "confianca": "alta | media | baixa",
    "acao_sugerida": "próxima ação concreta para o cliente"
}}

REGRAS:
- Se tipo=reclamacao: tom empático, peça desculpas, ofereça solução
- Se tipo=duvida: tom informativo, responda claramente
- Se tipo=elogio: tom caloroso, agradeça
- Se tipo=sugestao: tom receptivo, valorize a contribuição
</instrucoes>"""

    def get_prompt_classificar(self, input_usuario: str) -> str:
        """Retorna prompt da etapa 1 com Template Pattern."""
        return self.TEMPLATE_CLASSIFICAR.format(input_usuario=input_usuario)

    def get_prompt_processar(self, tipo: str, classificacao_json: str, input_usuario: str) -> str:
        """Retorna prompt da etapa 2 conforme o tipo (condicional)."""
        templates = {
            "reclamacao": self.TEMPLATE_PROCESSAR_RECLAMACAO,
            "duvida": self.TEMPLATE_PROCESSAR_DUVIDA,
            "elogio": self.TEMPLATE_PROCESSAR_ELOGIO,
            "sugestao": self.TEMPLATE_PROCESSAR_SUGESTAO,
        }
        template = templates.get(tipo, self.TEMPLATE_PROCESSAR_DUVIDA)
        return template.format(
            classificacao_json=classificacao_json,
            input_usuario=input_usuario,
        )

    def get_prompt_responder(self, processamento_json: str, tipo: str) -> str:
        """Retorna prompt da etapa 3 com Recipe Pattern."""
        return self.TEMPLATE_RESPONDER.format(
            processamento_json=processamento_json,
            tipo=tipo,
        )

    def get_system_prompt(self) -> str:
        """Retorna system prompt com Persona Pattern."""
        return self.PERSONA
