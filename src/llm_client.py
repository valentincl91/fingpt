import requests
import json

class LocalLLM:
    def __init__(self, model="qwen2.5:3b", host="http://localhost:11434"):
        self.model = model
        self.host = host

    def generate(self, prompt, temperature=0.1):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 2048
            }
        }
        
        try:
            response = requests.post(f"{self.host}/api/generate", json=payload)
            response.raise_for_status()
            return response.json()['response']
        except Exception as e:
            return f"Erro na geração: {str(e)}"
