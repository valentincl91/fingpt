from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import os

DB_PATH = "vectorstore"

# Embeddings (cache local, sem baixar toda hora)
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    cache_folder="./models"
)

# Documentos macro (exemplo inicial)
docs = [
    Document(page_content="""
Data: 2026-01-28
Mercado: EUA
Resumo macro:
Expectativa de decisão do FED amanhã.
Mercado reduz risco.
Viés: Risk-Off
"""),
    Document(page_content="""
Data: 2026-01-28
Mercado: Brasil
Resumo macro:
IPCA dentro do esperado.
Juros longos estáveis.
Viés: Neutro
""")
]

# Cria ou atualiza o FAISS
if os.path.exists(DB_PATH):
    db = FAISS.load_local(
        DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )
    db.add_documents(docs)
else:
    db = FAISS.from_documents(docs, embeddings)

db.save_local(DB_PATH)
print("📥 Macro e notícias ingeridos com sucesso")
