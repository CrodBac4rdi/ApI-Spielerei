from datetime import datetime
from llm import LLM

arbeiter = LLM("nvidia/nemotron-3.5-lightning-30b-a3b", denken=False)

def uhrzeit():
    return datetime.now().strftime("%H:%M:%S")


def addieren(a, b):
    return a + b

def frage_arbeiter(aufgabe):
    return arbeiter.frage(aufgabe)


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
            "description": "Delegiert einfache Textaufgaben (Übersetzen, Zusammenfassen, Umformulieren, kurze Texte schreiben) an ein schnelles, günstiges Modell.",
            "parameters": {
                "type": "object",
                "properties": {
                    "aufgabe": {"type": "string", "description": "Die vollständige Aufgabe für das Modell"},
                },
                "required": ["aufgabe"],
            },
        },
    },
]

FUNKTIONEN = {"uhrzeit": uhrzeit, "addieren": addieren, "frage_arbeiter": frage_arbeiter}