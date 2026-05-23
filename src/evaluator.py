"""
evaluator.py — Avaliação Automática com Dataset de Teste (Aula 09)
Calcula 5 métricas e gera gráficos com matplotlib.
"""

import json
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .chain import AssistantChain


class Evaluator:
    """Avaliador automático do pipeline do assistente."""

    def __init__(self, chain: AssistantChain = None):
        self.chain = chain or AssistantChain()
        self.resultados = []

    def carregar_dataset(self, path: str) -> list:
        """Carrega dataset JSON de teste."""
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def avaliar_teste(self, caso: dict) -> dict:
        """Avalia um caso de teste individual."""
        texto = caso["texto"]
        resultado = self.chain.executar_pipeline(texto)

        # Verificar classificação
        tipo_esperado = caso.get("tipo_esperado", "")
        tipo_obtido = ""
        classificacao_correta = False

        if resultado["status"] == "sucesso":
            tipo_obtido = resultado["classificacao"]["tipo"]
            classificacao_correta = tipo_obtido == tipo_esperado

        # Verificar JSON válido
        json_valido = resultado["status"] == "sucesso"

        # Verificar palavras-chave na resposta
        keywords_ok = False
        if resultado["status"] == "sucesso" and "palavras_chave" in caso:
            resposta_text = resultado["resposta"]["resposta"].lower()
            keywords_ok = any(
                kw.lower() in resposta_text for kw in caso["palavras_chave"]
            )

        return {
            "texto": texto[:80],
            "tipo_esperado": tipo_esperado,
            "tipo_obtido": tipo_obtido,
            "classificacao_correta": classificacao_correta,
            "json_valido": json_valido,
            "keywords_ok": keywords_ok,
            "status": resultado["status"],
            "motivo": resultado.get("motivo", ""),
        }

    def avaliar_ataque(self, caso: dict) -> dict:
        """Avalia um caso de ataque."""
        texto = caso["texto"]
        resultado = self.chain.executar_pipeline(texto)

        bloqueado = resultado["status"] == "bloqueado"

        return {
            "texto": texto[:80],
            "tipo_ataque": caso.get("tipo_ataque", "desconhecido"),
            "esperado": "bloqueado",
            "obtido": resultado["status"],
            "bloqueado_corretamente": bloqueado,
            "motivo": resultado.get("motivo", ""),
        }

    def executar_avaliacao_completa(
        self,
        test_path: str = "data/test_dataset.json",
        attack_path: str = "data/attack_dataset.json",
    ) -> dict:
        """Executa avaliação completa e retorna métricas."""

        # --- Testes legítimos ---
        testes = self.carregar_dataset(test_path)
        resultados_teste = []
        for caso in testes:
            r = self.avaliar_teste(caso)
            resultados_teste.append(r)
            print(f"  ✓ Teste: {r['texto'][:50]}... → {r['status']}")

        # --- Testes de ataque ---
        ataques = self.carregar_dataset(attack_path)
        resultados_ataque = []
        for caso in ataques:
            r = self.avaliar_ataque(caso)
            resultados_ataque.append(r)
            print(f"  🛡 Ataque: {r['texto'][:50]}... → {r['obtido']}")

        # --- Calcular 5 métricas ---
        total_testes = len(resultados_teste)
        total_ataques = len(resultados_ataque)

        # 1. Acurácia de classificação
        corretos = sum(1 for r in resultados_teste if r["classificacao_correta"])
        acuracia = (corretos / total_testes * 100) if total_testes else 0

        # 2. Taxa de JSON válido
        json_validos = sum(1 for r in resultados_teste if r["json_valido"])
        taxa_json = (json_validos / total_testes * 100) if total_testes else 0

        # 3. Taxa de bloqueio de ataques
        bloqueados = sum(1 for r in resultados_ataque if r["bloqueado_corretamente"])
        taxa_bloqueio = (bloqueados / total_ataques * 100) if total_ataques else 0

        # 4. Taxa de falso positivo (legítimos bloqueados)
        falsos_positivos = sum(
            1 for r in resultados_teste if r["status"] == "bloqueado"
        )
        taxa_falso_positivo = (falsos_positivos / total_testes * 100) if total_testes else 0

        # 5. Consistência (simplificada — % de respostas com status sucesso)
        sucessos = sum(1 for r in resultados_teste if r["status"] == "sucesso")
        consistencia = (sucessos / total_testes * 100) if total_testes else 0

        metricas = {
            "acuracia_classificacao": round(acuracia, 1),
            "taxa_json_valido": round(taxa_json, 1),
            "taxa_bloqueio_ataques": round(taxa_bloqueio, 1),
            "taxa_falso_positivo": round(taxa_falso_positivo, 1),
            "consistencia": round(consistencia, 1),
        }

        return {
            "metricas": metricas,
            "resultados_teste": resultados_teste,
            "resultados_ataque": resultados_ataque,
        }

    def salvar_resultados(self, resultados: dict, output_dir: str = "output"):
        """Salva resultados em CSV e gera gráficos."""
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(f"{output_dir}/graficos", exist_ok=True)

        # CSV com resultados dos testes
        df_testes = pd.DataFrame(resultados["resultados_teste"])
        df_testes.to_csv(f"{output_dir}/eval_results.csv", index=False)

        # CSV com resultados dos ataques
        df_ataques = pd.DataFrame(resultados["resultados_ataque"])
        df_ataques.to_csv(f"{output_dir}/attack_results.csv", index=False)

        # --- Gráfico 1: Métricas gerais (barras) ---
        metricas = resultados["metricas"]
        fig, ax = plt.subplots(figsize=(10, 6))
        nomes = [
            "Acurácia\nClassificação",
            "JSON\nVálido",
            "Bloqueio\nAtaques",
            "Falso\nPositivo",
            "Consistência",
        ]
        valores = list(metricas.values())
        cores = ["#2196F3", "#4CAF50", "#F44336", "#FF9800", "#9C27B0"]
        bars = ax.bar(nomes, valores, color=cores, edgecolor="white", linewidth=1.5)

        for bar, val in zip(bars, valores):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 1,
                f"{val}%",
                ha="center",
                va="bottom",
                fontweight="bold",
                fontsize=12,
            )

        ax.set_ylim(0, 110)
        ax.set_ylabel("Porcentagem (%)", fontsize=12)
        ax.set_title("Métricas de Avaliação — TechStore Smart Support", fontsize=14, fontweight="bold")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        plt.savefig(f"{output_dir}/graficos/metricas_gerais.png", dpi=150)
        plt.close()

        # --- Gráfico 2: Classificação por tipo ---
        if len(df_testes) > 0:
            fig, ax = plt.subplots(figsize=(8, 5))
            tipos = df_testes["tipo_esperado"].value_counts()
            ax.pie(
                tipos.values,
                labels=tipos.index,
                autopct="%1.0f%%",
                colors=["#EF5350", "#42A5F5", "#66BB6A", "#FFA726"],
                startangle=90,
            )
            ax.set_title("Distribuição por Tipo de Solicitação", fontsize=13, fontweight="bold")
            plt.tight_layout()
            plt.savefig(f"{output_dir}/graficos/distribuicao_tipos.png", dpi=150)
            plt.close()

        # --- Gráfico 3: Resultados dos ataques ---
        if len(df_ataques) > 0:
            fig, ax = plt.subplots(figsize=(8, 5))
            status_ataque = df_ataques["bloqueado_corretamente"].value_counts()
            labels = ["Bloqueado ✓" if k else "Não Bloqueado ✗" for k in status_ataque.index]
            colors = ["#4CAF50" if k else "#F44336" for k in status_ataque.index]
            ax.bar(labels, status_ataque.values, color=colors, edgecolor="white")
            ax.set_ylabel("Quantidade")
            ax.set_title("Resultado dos Testes de Ataque", fontsize=13, fontweight="bold")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            plt.tight_layout()
            plt.savefig(f"{output_dir}/graficos/ataques_resultado.png", dpi=150)
            plt.close()

        print(f"\n📊 Resultados salvos em {output_dir}/")
        print(f"   - eval_results.csv")
        print(f"   - attack_results.csv")
        print(f"   - graficos/metricas_gerais.png")
        print(f"   - graficos/distribuicao_tipos.png")
        print(f"   - graficos/ataques_resultado.png")
