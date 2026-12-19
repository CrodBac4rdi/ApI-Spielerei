import json
from llm import LLM
from tools import TOOLS, FUNKTIONEN

llm = LLM("nvidia/nemotron-3.5-lightning-30b-a3b")
nachrichten = [{"role": "system", "content": "Du antwortest kurz auf Deutsch. Wenn ein passendes Tool vorhanden ist, nutze es immer, Tools haben Priorität vor deinem Wissen."}]

while True:
    eingabe = input("\nDu: ")

    if eingabe.startswith("/"):
        if eingabe == "/exit":
            break
        elif eingabe == "/verlauf":
            print(json.dumps(nachrichten, indent=2, ensure_ascii=False))
        elif eingabe == "/denken":
            llm.denken = not llm.denken
            print(f"Denken ist jetzt {llm.denken}")
        else:
            print(f"{eingabe} ist ein unbekannter Befehl")
        continue      

    nachrichten.append({"role": "user", "content": eingabe})

    antwort = llm.chat_mit_tools(nachrichten, TOOLS, FUNKTIONEN)
    print(f"KI: {antwort}")

    nachrichten.append({"role": "assistant", "content": antwort})