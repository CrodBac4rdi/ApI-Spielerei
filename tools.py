from datetime import datetime
from llm import LLM
import config
 
arbeiter = LLM(config.MODELL_ARBEITER, denken=config.ARBEITER_DENKT)
ARBEITER_PROMPT = config.lade_prompt("arbeiter")
 
 
# ---------- Die Funktionen, die das Modell aufrufen darf ----------
 
def uhrzeit():
    return datetime.now().strftime("%H:%M:%S")
 
 
def addieren(a, b):
    return a + b
 
 
def frage_arbeiter(aufgabe):
    print(f"[Arbeiter] {aufgabe}")
    return arbeiter.frage(aufgabe, system=ARBEITER_PROMPT)
 
 
FUNKTIONEN = {
    "uhrzeit": uhrzeit,
    "addieren": addieren,
    "frage_arbeiter": frage_arbeiter,
}
 
 
# ---------- Beschreibungen für das Modell ----------
 
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "uhrzeit",
            "description": "Gibt die aktuelle Uhrzeit zurück.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "addieren",
            "description": "Addiert zwei Zahlen exakt.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "frage_arbeiter",
            "description": "Delegiert einfache Textaufgaben (Übersetzen, Zusammenfassen, Umformulieren, kurze Texte) an ein schnelles, günstiges Modell.",
            "parameters": {
                "type": "object",
                "properties": {
                    "aufgabe": {
                        "type": "string",
                        "description": "Präzise, ohne Rückfragen lösbare Aufgabe inklusive gewünschtem Ausgabeformat.",
                    },
                },
                "required": ["aufgabe"],
            },
        },
    },
]
 