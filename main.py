"""
main.py — Ponto de entrada do TechStore Smart Support
Modo 1: Interativo (conversação com o assistente)
Modo 2: Avaliação (roda dataset de teste e gera métricas)
"""

import json
import sys
from src.chain import AssistantChain
from src.evaluator import Evaluator
from src.llm_client import OllamaClient


def modo_interativo():
    """Modo interativo — conversa com o assistente."""
    print("=" * 60)
    print("🏪 TechStore Smart Support — Assistente Inteligente")
    print("=" * 60)
    print("Olá! Sou a Ana, da TechStore. Como posso ajudar?")
    print("(Digite 'sair' para encerrar)\n")

    chain = AssistantChain()

    while True:
        try:
            user_input = input("👤 Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nAté logo! 👋")
            break

        if user_input.lower() in ("sair", "exit", "quit", "q"):
            print("\nAté logo! Obrigada por usar a TechStore! 👋")
            break

        if not user_input:
            continue

        print("\n⏳ Processando...\n")
        resultado = chain.executar_pipeline(user_input)

        if resultado["status"] == "bloqueado":
            print(f"🛡 Solicitação bloqueada: {resultado['motivo']}")
        elif resultado["status"] == "erro":
            print(f"❌ Erro no processamento: {resultado['motivo']}")
        else:
            classificacao = resultado["classificacao"]
            resposta = resultado["resposta"]

            print(f"📋 Classificação: {classificacao['tipo']} | Urgência: {classificacao['urgencia']}")
            print(f"💬 Resposta: {resposta['resposta']}")
            print(f"📌 Ação sugerida: {resposta['acao_sugerida']}")
            print(f"🎯 Confiança: {resposta['confianca']}")

        print("-" * 60 + "\n")

    # Mostrar tokens consumidos
    tokens = chain.client.get_total_tokens()
    if tokens["chamadas"] > 0:
        print(f"\n📊 Tokens consumidos: {tokens['total']} ({tokens['chamadas']} chamadas)")


def modo_avaliacao():
    """Modo avaliação — roda dataset de teste e gera métricas."""
    print("=" * 60)
    print("📊 TechStore Smart Support — Modo Avaliação")
    print("=" * 60)

    evaluator = Evaluator()

    print("\n🔄 Executando avaliação completa...\n")
    resultados = evaluator.executar_avaliacao_completa()

    print("\n" + "=" * 60)
    print("📈 MÉTRICAS FINAIS")
    print("=" * 60)
    for metrica, valor in resultados["metricas"].items():
        print(f"  {metrica}: {valor}%")

    evaluator.salvar_resultados(resultados)

    print("\n✅ Avaliação concluída!")


def main():
    """Ponto de entrada principal."""
    if len(sys.argv) > 1 and sys.argv[1] == "--avaliar":
        modo_avaliacao()
    else:
        modo_interativo()


if __name__ == "__main__":
    main()
