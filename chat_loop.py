import json
from llm import LLM

llm = LLM("nvidia/nemotron-3.5-lightning-30b-a3b")
nachrichten = [{"role": "system", "content": "Du antwortest kurz auf Deutsch."}]

while True:
    eingabe = input("\nDu: ")
    if eingabe == "exit":
        break
    if eingabe == "/verlauf":
        print(json.dumps(nachrichten, indent=2, ensure_ascii=False))
        continue

    nachrichten.append({"role": "user", "content": eingabe})
    antwort = llm.chat(nachrichten)
    nachrichten.append({"role": "assistant", "content": antwort})