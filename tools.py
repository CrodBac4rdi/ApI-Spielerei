from datetime import datetime


def uhrzeit():
    return datetime.now().strftime("%H:%M:%S")


def addieren(a, b):
    return a + b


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
]

FUNKTIONEN = {"uhrzeit": uhrzeit, "addieren": addieren}