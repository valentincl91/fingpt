from langchain_community.llms import Ollama

# LLM LOCAL (modelo que você TEM)
llm = Ollama(
    model="qwen2.5:3b",
    temperature=0.2
)

def call_llm(prompt: str) -> str:
    return llm.invoke(prompt)
