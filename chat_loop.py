import json
from llm import LLM
from tools import TOOLS, FUNKTIONEN
import config
 
 
def main():
    kopf = LLM(config.MODELL_KOPF, denken=config.KOPF_DENKT)
    nachrichten = [{"role": "system", "content": config.lade_prompt("kopf")}]
 
    while True:
        eingabe = input("\nDu: ")
 
        if eingabe.startswith("/"):
            if eingabe == "/exit":
                break
            elif eingabe == "/verlauf":
                print(json.dumps(nachrichten, indent=2, ensure_ascii=False))
            elif eingabe == "/denken":
                kopf.denken = not kopf.denken
                print(f"Denken ist jetzt {kopf.denken}")
            else:
                print(f"{eingabe} ist ein unbekannter Befehl")
            continue
 
        nachrichten.append({"role": "user", "content": eingabe})
        antwort = kopf.chat_mit_tools(nachrichten, TOOLS, FUNKTIONEN)
        nachrichten.append({"role": "assistant", "content": antwort})
 
 
if __name__ == "__main__":
    main()
 