import os
import json
from datetime import datetime

class CallLogger:
    def __init__(self, dateipfad="logs/calls.jsonl"):
        self.dateipfad = dateipfad
        os.makedirs(os.path.dirname(dateipfad), exist_ok=True)

    def log(self, eintrag):
        eintrag["zeit"] = datetime.now().isoformat()
        with open(self.dateipfad, "a", encoding="utf-8") as f:
            f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")