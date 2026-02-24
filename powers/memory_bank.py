import json
import os
from datetime import datetime


class MemoryBank:
    """Memória persistente do JARVIS — lembra de tudo."""

    def __init__(self, path="jarvis_memory.json"):
        self.path = path
        self.memories = self._load()

    def _load(self):
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"facts": [], "preferences": {}, "conversations": []}

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.memories, f, ensure_ascii=False, indent=2)

    def remember(self, fact):
        """Armazena um fato na memória."""
        entry = {"fact": fact, "timestamp": datetime.now().isoformat()}
        self.memories["facts"].append(entry)
        self._save()
        return {"status": "Memorizado.", "fact": fact}

    def recall(self, keyword=""):
        """Busca memórias por palavra-chave."""
        if not keyword:
            return {"facts": self.memories["facts"][-10:]}
        matches = [m for m in self.memories["facts"] if keyword.lower() in m["fact"].lower()]
        return {"query": keyword, "results": matches}

    def set_preference(self, key, value):
        """Define uma preferência do Criador."""
        self.memories["preferences"][key] = value
        self._save()
        return {"status": "Preferência salva.", "key": key, "value": value}

    def get_preferences(self):
        return self.memories["preferences"]

    def save_conversation(self, summary):
        """Salva resumo de conversa."""
        entry = {"summary": summary, "timestamp": datetime.now().isoformat()}
        self.memories["conversations"].append(entry)
        self._save()
        return {"status": "Conversa salva."}

    def forget(self, keyword):
        """Remove memórias que contenham a palavra-chave."""
        before = len(self.memories["facts"])
        self.memories["facts"] = [m for m in self.memories["facts"] if keyword.lower() not in m["fact"].lower()]
        after = len(self.memories["facts"])
        self._save()
        return {"removed": before - after}