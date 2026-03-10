import sys
import os

# Garante que o python ache a pasta src
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.llm_client import LocalLLM
from src.prompts import *

# 1. Configuração
MODELO = "qwen2.5:3b"
llm = LocalLLM(model=MODELO)

# 2. Dados de Teste (Simulando Bitcoin)
market_data = {
    "tecnico": "Preço: $65,000. RSI: 75 (Sobrecomprado). MM200: $58,000 (Preço acima da média). Volume: Decrescente nos últimos 3 dias.",
    "sentimento": "Manchetes: 'ETF de Bitcoin atrai bilhões', 'SEC processa corretora cripto', 'Influencers otimistas no Twitter'.",
    "macro": "FED manteve juros altos. Inflação nos EUA subiu levemente. Dólar se fortalecendo globalmente.",
    "risco": "Volatilidade implícita em 60%. Alta alavancagem nos mercados futuros."
}

def run_pipeline():
    print(f"🚀 Iniciando Pipeline FinGPT com {MODELO}...\n")

    # --- AGENTE 1 ---
    print("📈 Agente 1: Analisando Gráficos...")
    prompt_tec = TECHNICAL_AGENT_PROMPT.format(data=market_data['tecnico'])
    relatorio_tec = llm.generate(prompt_tec)
    print("   -> Concluído.")

    # --- AGENTE 2 ---
    print("📰 Agente 2: Lendo Notícias...")
    prompt_sent = SENTIMENT_AGENT_PROMPT.format(data=market_data['sentimento'])
    relatorio_sent = llm.generate(prompt_sent)
    print("   -> Concluído.")

    # --- AGENTE 3 ---
    print("🌍 Agente 3: Analisando Economia...")
    prompt_macro = MACRO_AGENT_PROMPT.format(data=market_data['macro'])
    relatorio_macro = llm.generate(prompt_macro)
    print("   -> Concluído.")

    # --- AGENTE 4 ---
    print("⚠️ Agente 4: Calculando Riscos...")
    prompt_risk = RISK_AGENT_PROMPT.format(data=market_data['risco'])
    relatorio_risk = llm.generate(prompt_risk)
    print("   -> Concluído.")

    # --- AGENTE 5 (FINAL) ---
    print("🧠 Agente 5: CONSOLIDANDO TESE FINAL...")
    prompt_final = CONSOLIDATOR_PROMPT.format(
        tech_report=relatorio_tec,
        sent_report=relatorio_sent,
        macro_report=relatorio_macro,
        risk_report=relatorio_risk
    )
    
    tese_final = llm.generate(prompt_final, temperature=0.2)
    
    print("\n" + "="*40)
    print("RELATÓRIO FINAL DE IA")
    print("="*40 + "\n")
    print(tese_final)

    # Salvar
    with open("output/relatorio_final.md", "w") as f:
        f.write(tese_final)
    print("\n✅ Relatório salvo na pasta output!")

if __name__ == "__main__":
    run_pipeline()
