"""Zentrale Einstellungen. Alles, was man mal ändern will, steht hier."""
from pathlib import Path
 
# API
BASE_URL = "https://integrate.api.nvidia.com/v1"
TIMEOUT_S = 120
 
# Modelle
MODELL_KOPF = "nvidia/nemotron-3.5-lightning-30b-a3b"
MODELL_ARBEITER = "nvidia/nemotron-3.5-lightning-30b-a3b"
KOPF_DENKT = True
ARBEITER_DENKT = False
 
# Logging
LOG_PFAD = "logs/calls.jsonl"
 
# Prompts liegen als Textdateien im Ordner prompts/
PROMPT_ORDNER = Path(__file__).parent / "prompts"
 
 
def lade_prompt(name):
    return (PROMPT_ORDNER / f"{name}.md").read_text(encoding="utf-8").strip()
 