import os
import streamlit as st
from groq import Groq
import yfinance as yf
from duckduckgo_search import DDGS

# --- ÁREA DE SEGURANÇA ---
# Defina a variável de ambiente GROQ_API_KEY antes de rodar:
#   export GROQ_API_KEY="sua-chave-aqui"
CHAVE_SECRETA = os.environ.get("GROQ_API_KEY", "")

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Aladdin OpenSource", page_icon="🧞‍♂️", layout="wide")
st.title("🧞‍♂️ Aladdin OpenSource (FinGPT)")
st.caption("Engine: Llama 3.3 + Yahoo Finance + DuckDuckGo News")

# --- FUNÇÃO DE BUSCA BLINDADA (Plano A + Plano B) ---
def buscar_noticias_resiliente(ticker):
    """Tenta buscar no DuckDuckGo. Se falhar, usa o Yahoo como estepe."""
    lista_noticias = []
    
    # PLANO A: DuckDuckGo (Notícias em Português)
    try:
        with DDGS() as ddgs:
            # Melhora o termo de busca para garantir resultados
            termo = f"{ticker} criptomoedas investimento" if "BTC" in ticker or "ETH" in ticker else f"{ticker} ações mercado financeiro"
            
            # Busca específica na aba 'News'
            resultados = ddgs.news(termo, region="br-pt", safesearch="off", max_results=4)
            
            for r in resultados:
                lista_noticias.append(f"[WEB] {r['title']} (Fonte: {r['source']})")
                
    except Exception as e:
        print(f"Erro no DuckDuckGo: {e}") # Mostra no terminal para debug
    
    # PLANO B: Yahoo Finance (Se o Plano A vier vazio)
    if not lista_noticias:
        try:
            stock = yf.Ticker(ticker)
            news = stock.news[:3]
            for n in news:
                lista_noticias.append(f"[YAHOO] {n['title']} (Em Inglês)")
        except:
            lista_noticias.append("Nenhuma notícia encontrada em nenhuma fonte.")
            
    return lista_noticias

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("📡 Radar de Mercado")
    ticker = st.text_input("Símbolo (ex: BTC-USD, PETR4.SA):", "BTC-USD").upper()
    
    if st.button("🔍 Analisar Agora"):
        with st.spinner(f"Consultando o oráculo sobre {ticker}..."):
            try:
                # 1. DADOS TÉCNICOS
                stock = yf.Ticker(ticker)
                hist = stock.history(period="6mo")
                
                if hist.empty:
                    st.error("Ativo não encontrado!")
                    st.stop()

                # Cálculos
                ultimo_preco = hist['Close'].iloc[-1]
                sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
                sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
                
                # RSI
                delta = hist['Close'].diff()
                ganho = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                perda = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = ganho / perda
                rsi = 100 - (100 / (1 + rs)).iloc[-1]
                
                tendencia = "ALTA 🟢" if sma_20 > sma_50 else "BAIXA 🔴"
                if rsi > 70: rsi_texto = "Sobrecompra (Caro)"
                elif rsi < 30: rsi_texto = "Sobrevenda (Barato)" 
                else: rsi_texto = "Neutro"

                # 2. BUSCA DE NOTÍCIAS (Chama a função nova)
                manchetes = buscar_noticias_resiliente(ticker)

                # Guardar na Memória
                st.session_state.contexto_ativo = {
                    "ticker": ticker,
                    "preco": f"{ultimo_preco:.2f}",
                    "indicadores": f"RSI: {rsi:.0f} ({rsi_texto}) | Tendência: {tendencia}",
                    "noticias": manchetes
                }
                st.success("Análise Completa!")

            except Exception as e:
                st.error(f"Erro crítico: {e}")
                st.stop()

# --- INICIALIZAÇÃO DA IA ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": """
        Você é o ALADDIN.
        Seu trabalho é cruzar DADOS TÉCNICOS com NOTÍCIAS.
        
        Sempre comece sua resposta listando 2 ou 3 manchetes que você leu no contexto, por exemplo:
        "Notei nas notícias que [Citar Notícia]..."
        
        Depois dê o veredito técnico.
        """}
    ]

# --- DASHBOARD VISUAL ---
if "contexto_ativo" in st.session_state:
    ctx = st.session_state.contexto_ativo
    
    col1, col2 = st.columns(2)
    col1.metric("Preço", ctx["preco"])
    col2.metric("Técnica", ctx["indicadores"].split("|")[0])
    
    st.markdown("### 🗞️ Últimas do Mercado:")
    for n in ctx["noticias"]:
        st.caption(n)

# --- CHAT ---
if prompt := st.chat_input("Fale com o Aladdin..."):
    msg_usuario = prompt
    if "contexto_ativo" in st.session_state:
        d = st.session_state.contexto_ativo
        msg_usuario = f"""
        [DADOS TÉCNICOS]
        {d['indicadores']}
        
        [NOTÍCIAS COLETADAS]
        {d['noticias']}
        
        PERGUNTA: {prompt}
        """

    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": msg_usuario})

    try:
        client = Groq(api_key=CHAVE_SECRETA)
        
        def gerador():
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=st.session_state.messages,
                stream=True,
                temperature=0.5
            )
            for chunk in stream:
                txt = chunk.choices[0].delta.content
                if txt: yield txt

        with st.chat_message("assistant"):
            st.write_stream(gerador())
        
        st.session_state.messages.append({"role": "assistant", "content": "Resposta ok."})
        
    except Exception as e:
        st.error(f"Erro: {e}")
