import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
import hashlib

class ContextualMemory:
    def __init__(self, memory_file="contextual_memory.json"):
        self.memory_file = memory_file
        self.preferences = {}
        self.history = []
        self.long_term_memory = []
        self.session_context = {}
        self.load_memory()
        
    def remember_preference(self, key: str, value: Any) -> None:
        """Armazena uma preferência do usuário"""
        self.preferences[key] = {
            "value": value,
            "timestamp": datetime.now().isoformat(),
            "type": type(value).__name__
        }
        self.save_memory()
        print(f"🧠 Preferência armazenada: {key} = {value}")
        
    def recall_preference(self, key: str) -> Optional[Any]:
        """Recupera uma preferência armazenada"""
        pref = self.preferences.get(key)
        if pref:
            return pref["value"]
        return None
        
    def list_preferences(self) -> Dict[str, Any]:
        """Lista todas as preferências"""
        return {k: v["value"] for k, v in self.preferences.items()}
        
    def recall_history(self, action: str, context: Dict = None) -> None:
        """Registra uma ação no histórico"""
        entry = {
            "action": action,
            "timestamp": datetime.now().isoformat(),
            "context": context or {}
        }
        self.history.append(entry)
        # Manter apenas as últimas 100 entradas
        if len(self.history) > 100:
            self.history = self.history[-100:]
        self.save_memory()
        print(f"📜 Histórico registrado: {action}")
        
    def search_history(self, keyword: str) -> List[Dict]:
        """Busca no histórico por palavra-chave"""
        results = []
        for entry in self.history:
            if (keyword.lower() in entry["action"].lower() or 
                any(keyword.lower() in str(v).lower() for v in entry["context"].values())):
                results.append(entry)
        return results
        
    def add_long_term_memory(self, topic: str, information: str, importance: int = 1) -> None:
        """Adiciona informação à memória de longo prazo"""
        entry = {
            "id": hashlib.md5(f"{topic}_{information}".encode()).hexdigest()[:8],
            "topic": topic,
            "information": information,
            "importance": importance,
            "timestamp": datetime.now().isoformat()
        }
        
        # Evitar duplicatas
        existing_ids = [item["id"] for item in self.long_term_memory]
        if entry["id"] not in existing_ids:
            self.long_term_memory.append(entry)
            self.long_term_memory.sort(key=lambda x: x["importance"], reverse=True)
            # Manter apenas as 50 mais importantes
            if len(self.long_term_memory) > 50:
                self.long_term_memory = self.long_term_memory[:50]
            self.save_memory()
            print(f"💾 Memória de longo prazo: {topic}")
            
    def search_long_term_memory(self, query: str) -> List[Dict]:
        """Busca na memória de longo prazo"""
        results = []
        query_lower = query.lower()
        for entry in self.long_term_memory:
            if (query_lower in entry["topic"].lower() or 
                query_lower in entry["information"].lower()):
                results.append(entry)
        return sorted(results, key=lambda x: x["importance"], reverse=True)
        
    def set_session_context(self, key: str, value: Any) -> None:
        """Define contexto para a sessão atual"""
        self.session_context[key] = value
        print(f"⚡ Contexto de sessão: {key} = {value}")
        
    def get_session_context(self, key: str) -> Optional[Any]:
        """Obtém valor do contexto de sessão"""
        return self.session_context.get(key)
        
    def clear_session_context(self) -> None:
        """Limpa o contexto da sessão"""
        self.session_context = {}
        print("🧹 Contexto de sessão limpo")
        
    def get_conversation_context(self, limit: int = 5) -> Dict[str, Any]:
        """Obtém contexto completo para diálogos"""
        return {
            "preferences": self.list_preferences(),
            "recent_history": self.history[-limit:] if self.history else [],
            "session_context": self.session_context,
            "important_memories": self.long_term_memory[:10] if self.long_term_memory else []
        }
        
    def save_memory(self) -> None:
        """Salva toda a memória em arquivo"""
        try:
            data = {
                "preferences": self.preferences,
                "history": self.history,
                "long_term_memory": self.long_term_memory,
                "last_saved": datetime.now().isoformat()
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Erro ao salvar memória: {e}")
            
    def load_memory(self) -> None:
        """Carrega memória do arquivo"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.preferences = data.get("preferences", {})
                self.history = data.get("history", [])
                self.long_term_memory = data.get("long_term_memory", [])
                print(f"🧠 Memória carregada: {len(self.preferences)} preferências, {len(self.history)} históricos")
            except Exception as e:
                print(f"⚠️ Erro ao carregar memória: {e}")
                
    def forget_preference(self, key: str) -> bool:
        """Remove uma preferência"""
        if key in self.preferences:
            del self.preferences[key]
            self.save_memory()
            print(f"🗑️ Preferência removida: {key}")
            return True
        return False
        
    def clear_all_memory(self) -> None:
        """Limpa toda a memória (cuidado!)"""
        self.preferences = {}
        self.history = []
        self.long_term_memory = []
        self.session_context = {}
        self.save_memory()
        print("🧨 Toda a memória foi apagada!")
        
    def get_memory_stats(self) -> Dict[str, int]:
        """Obtém estatísticas da memória"""
        return {
            "preferences": len(self.preferences),
            "history_entries": len(self.history),
            "long_term_items": len(self.long_term_memory),
            "session_items": len(self.session_context)
        }

# Exemplo de uso
memory_context = ContextualMemory()

# Armazenar preferências
memory_context.remember_preference("idioma", "português")
memory_context.remember_preference("voz_preferida", "onyx")
memory_context.remember_preference("tema", "escuro")

# Registrar histórico
memory_context.recall_history("busca_realizada", {"query": "clima em São Paulo"})
memory_context.recall_history("poder_executado", {"poder": "sistema", "ação": "status"})

# Adicionar memória de longo prazo
memory_context.add_long_term_memory("projeto_jarvis", "Sistema de assistente pessoal avançado", importance=5)
memory_context.add_long_term_memory("tecnologias_usadas", "Python, Flask, OpenAI, XTTS", importance=4)

# Obter contexto para diálogos
context = memory_context.get_conversation_context()
print("Contexto da conversa:", json.dumps(context, indent=2, ensure_ascii=False))

# Buscar na memória
historico_busca = memory_context.search_history("busca")
print("Histórico de buscas:", historico_busca)

memorias_importantes = memory_context.search_long_term_memory("jarvis")
print("Memórias sobre JARVIS:", memorias_importantes)

# Estatísticas
stats = memory_context.get_memory_stats()
print("Estatísticas da memória:", stats)