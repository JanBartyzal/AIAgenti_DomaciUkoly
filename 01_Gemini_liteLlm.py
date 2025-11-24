import os
from openai import OpenAI

# 1. Nastavte základní URL na LiteLLM proxy server
# Používáme localhost (nebo 127.0.0.1), protože volání přichází z hostitelského PC
LITELLM_API_BASE = "http://localhost:4000"

# 2. Vytvořte klienta OpenAI
try:
    client = OpenAI(
        api_key="sk-not-required",
        base_url=LITELLM_API_BASE
    )

    # 3. Určete, který model z LiteLLM konfigurace chcete použít
    # Tento model je definován ve vašem litellm_config.yaml a proxy Ollamu
    GEMINI_MODEL_NAME = "gemini-flash-latest" 

    print(f"Připojuji se k LiteLLM na {LITELLM_API_BASE} a volám model {GEMINI_MODEL_NAME}...")

    # 4. Odešlete požadavek
    response = client.chat.completions.create(
        model=GEMINI_MODEL_NAME,
        messages=[
            {"role": "user", "content": "Popiš mi v krátkosti rozdíl mezi modelem Llama 3.2 a Phi-3."}
        ],
        max_tokens=300
    )

    # 5. Zpracujte odpověď
    content = response.choices[0].message.content
    print("\n✅ Úspěšná odpověď od LiteLLM/Gemini (Voláno z lokálního PC):")
    print("------------------------------------------------------------------")
    print(content)
    print("------------------------------------------------------------------")

except Exception as e:
    print(f"\n❌ CHYBA PŘI VOLÁNÍ LLM: Zkontrolujte, zda běží Docker, LiteLLM a Ollama.")
    print(f"Ujistěte se, že máte nainstalovanou knihovnu 'openai' a Docker je dostupný.")
    print(f"Detaily chyby: {e}")