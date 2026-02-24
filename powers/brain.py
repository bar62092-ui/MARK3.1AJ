import os
import sys
import importlib
from pathlib import Path

class Brain:
    """
    Núcleo de Processamento Sináptico (O Orquestrador do LAB).
    Este módulo atua como a artéria principal, integrando as funções cognitivas superiores.
    """
    def __init__(self, root_dir="."):
        self.root = Path(root_dir).resolve()
        self.lab_path = self.root / "LAB"
        self.powers_path = self.root / "powers"
        
        # Garante que o Python enxergue o LAB como parte do sistema nervoso
        if str(self.lab_path) not in sys.path:
            sys.path.append(str(self.lab_path))
            
        self.modules = {}
        self._initialize_synapses()

    def _initialize_synapses(self):
        """Mapeia e carrega dinamicamente as artérias do LAB."""
        lab_files = ["planner_engine", "learning_module", "logic_planner", 
                     "memory_contextual", "external_knowledge_integration", "implementacoes"]
        
        for mod_name in lab_files:
            try:
                module = importlib.import_module(mod_name)
                importlib.reload(module)
                # Tenta instanciar a classe correspondente se existir (ex: LearningModule)
                class_name = "".join(x.capitalize() for x in mod_name.split("_"))
                if hasattr(module, class_name):
                    self.modules[mod_name] = getattr(module, class_name)()
                else:
                    self.modules[mod_name] = module
            except Exception as e:
                print(f"[BRAIN ERROR] Falha ao conectar artéria {mod_name}: {e}")

    def think(self, user_input, current_context=None):
        """
        Cadeia de Raciocínio (Chain-of-Thought):
        1. Contextualiza (memory_contextual)
        2. Planeja a estratégia (planner_engine)
        3. Valida a lógica/risco (logic_planner)
        """
        # 1. Recuperar contexto da memória
        context = ""
        if "memory_contextual" in self.modules:
            context = self.modules["memory_contextual"].get_context(user_input)
            
        # 2. Planejar execução
        plan = None
        if "planner_engine" in self.modules:
            plan = self.modules["planner_engine"].create_plan(user_input, context)
            
        # 3. Validar lógica e recursos (RAM/CPU)
        if "logic_planner" in self.modules:
            validation = self.modules["logic_planner"].check_resources(plan)
            if not validation.get("safe"):
                return {"action": "abort", "reason": "Risco de sobrecarga do sistema."}

        return {
            "context": context,
            "plan": plan,
            "status": "Ready for Execution"
        }

    def learn_from_result(self, action, result, success):
        """Artéria de feedback para o Learning Module."""
        if "learning_module" in self.modules:
            return self.modules["learning_module"].process_feedback(action, result, success)
        return None

# Instância global para ser usada pelo server.py
brain_central = Brain()