import threading
import time
import jarvis_memory  # Seu módulo de memória

# Importa o módulo de busca adaptado (sem espaços no nome)
import Web Search_module  # nome do arquivo python com seu WebSearch adaptado

class BrainEngine:
    def __init__(self, openai_client):
        self.client = openai_client
        self.current_thought = ""
        self.searcher = Web Search_module.WebSearch()  # instancia o motor de busca

    def decide_and_act(self, user_input, context):
        """
        Raciocínio: Decide se precisa de busca externa ou apenas memória.
        """
        # 1. Consulta Memória de Longo Prazo
        memoria = jarvis_memory.get_context()
        
        # 2. Lógica de Raciocínio Simples (Chain of Thought)
        needs_internet = any(word in user_input.lower() for word in ["hoje", "agora", "notícia", "preço", "quem é", "onde está"])
        
        info_externa = ""
        if needs_internet:
            self.current_thought = "Buscando informações em tempo real na rede..."
            # Usa a instância para buscar
            search_results = self.searcher.search(user_input, max_results=3)
            snippets = []
            for r in search_results.get("results", []):
                title = r.get("title", "")
                text = r.get("text", "")
                snippets.append(f"{title}: {text}")
            info_externa = " | ".join(snippets) if snippets else "Nenhum dado recente encontrado."

        # 3. Construção do Prompt Híbrido
        prompt_final = f"""
SISTEMA DE RACIOCÍNIO JARVIS
Contexto de Memória: {memoria}
Informação da Internet: {info_externa}
Entrada do Usuário: {user_input}

Instrução: Combine sua personalidade sarcástica com os dados acima. 
Se usou a internet, cite a fonte de forma elegante.
"""
        
        return prompt_final

# A instância será criada no server.py