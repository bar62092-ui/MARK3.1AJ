import time
from typing import List, Dict, Any, Optional
from enum import Enum

class ActionStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class Action:
    def __init__(self, name: str, description: str, dependencies: List[str] = None, 
                 estimated_time: int = 0, priority: int = 1):
        self.name = name
        self.description = description
        self.dependencies = dependencies or []
        self.estimated_time = estimated_time  # em segundos
        self.priority = priority
        self.status = ActionStatus.PENDING
        self.created_at = time.time()
        self.started_at = None
        self.completed_at = None
        self.result = None
        self.error = None

    def start(self):
        self.status = ActionStatus.IN_PROGRESS
        self.started_at = time.time()

    def complete(self, result: Any = None):
        self.status = ActionStatus.COMPLETED
        self.completed_at = time.time()
        self.result = result

    def fail(self, error: str):
        self.status = ActionStatus.FAILED
        self.completed_at = time.time()
        self.error = error

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "dependencies": self.dependencies,
            "estimated_time": self.estimated_time,
            "priority": self.priority,
            "status": self.status.value,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "result": self.result,
            "error": self.error
        }

class LogicPlanner:
    def __init__(self):
        self.actions = {}  # name -> Action
        self.action_order = []  # ordem de execução
        self.completed_actions = set()
        self.failed_actions = set()

    def add_action(self, action: Action):
        """Adiciona uma ação ao planejador"""
        self.actions[action.name] = action
        print(f"✅ Ação adicionada: {action.name}")

    def add_action_simple(self, name: str, description: str, dependencies: List[str] = None,
                         estimated_time: int = 0, priority: int = 1):
        """Adiciona uma ação de forma simplificada"""
        action = Action(name, description, dependencies, estimated_time, priority)
        self.add_action(action)
        return action

    def get_action(self, name: str) -> Optional[Action]:
        """Obtém uma ação pelo nome"""
        return self.actions.get(name)

    def can_execute(self, action_name: str) -> bool:
        """Verifica se uma ação pode ser executada (todas dependências completas)"""
        action = self.actions.get(action_name)
        if not action:
            return False
        
        # Verifica se todas as dependências foram completadas
        for dep in action.dependencies:
            if dep not in self.completed_actions:
                return False
        return True

    def get_ready_actions(self) -> List[Action]:
        """Obtém todas as ações que podem ser executadas agora"""
        ready = []
        for name, action in self.actions.items():
            if (action.status == ActionStatus.PENDING and 
                self.can_execute(name) and 
                name not in self.failed_actions):
                ready.append(action)
        # Ordena por prioridade (maior primeiro)
        return sorted(ready, key=lambda x: x.priority, reverse=True)

    def plan(self) -> List[str]:
        """Planeja a ordem de execução das ações"""
        # Reset para novo planejamento
        self.action_order = []
        self.completed_actions = set()
        self.failed_actions = set()
        
        # Marcar ações já completadas como tal
        for name, action in self.actions.items():
            if action.status == ActionStatus.COMPLETED:
                self.completed_actions.add(name)
        
        planned_order = []
        remaining_actions = set(self.actions.keys())
        max_iterations = len(self.actions) * 2  # Prevenir loops infinitos
        iterations = 0
        
        while remaining_actions and iterations < max_iterations:
            iterations += 1
            ready_actions = self.get_ready_actions()
            
            if not ready_actions:
                # Verificar se há ações bloqueadas
                blocked = [name for name in remaining_actions 
                          if not self.can_execute(name)]
                if blocked:
                    raise Exception(f"Ações bloqueadas por dependências cíclicas: {blocked}")
                break
                
            # Adicionar ações prontas à ordem (ordenadas por prioridade)
            for action in ready_actions:
                if action.name in remaining_actions:
                    planned_order.append(action.name)
                    remaining_actions.remove(action.name)
        
        if remaining_actions:
            raise Exception(f"Ações não puderam ser planejadas: {remaining_actions}")
            
        self.action_order = planned_order
        print(f"📋 Plano gerado com {len(planned_order)} ações")
        return planned_order

    def execute_plan(self, action_executor=None) -> Dict[str, Any]:
        """Executa o plano gerado"""
        if not self.action_order:
            self.plan()
        
        results = {
            "success": True,
            "executed_actions": [],
            "failed_actions": [],
            "total_time": 0
        }
        
        start_time = time.time()
        
        for action_name in self.action_order:
            action = self.actions[action_name]
            
            try:
                action.start()
                print(f"🚀 Executando: {action.name}")
                
                # Executar ação (usar executor personalizado se fornecido)
                if action_executor:
                    result = action_executor(action)
                else:
                    result = self._default_execute(action)
                
                action.complete(result)
                self.completed_actions.add(action_name)
                results["executed_actions"].append(action.to_dict())
                print(f"✅ Concluído: {action.name}")
                
            except Exception as e:
                action.fail(str(e))
                self.failed_actions.add(action_name)
                results["failed_actions"].append(action.to_dict())
                results["success"] = False
                print(f"❌ Falhou: {action.name} - {e}")
                
        results["total_time"] = time.time() - start_time
        return results

    def _default_execute(self, action: Action) -> str:
        """Executor padrão para ações simples"""
        # Simular tempo de execução
        if action.estimated_time > 0:
            time.sleep(min(action.estimated_time, 2))  # Máximo 2 segundos para testes
        return f"Ação '{action.name}' executada com sucesso"

    def get_status(self) -> Dict[str, Any]:
        """Obtém status completo do planejador"""
        total = len(self.actions)
        completed = len([a for a in self.actions.values() if a.status == ActionStatus.COMPLETED])
        failed = len([a for a in self.actions.values() if a.status == ActionStatus.FAILED])
        pending = total - completed - failed
        
        return {
            "total_actions": total,
            "completed": completed,
            "failed": failed,
            "pending": pending,
            "success_rate": completed / total if total > 0 else 0,
            "actions": [action.to_dict() for action in self.actions.values()]
        }

    def reset(self):
        """Reseta o planejador para um novo plano"""
        for action in self.actions.values():
            action.status = ActionStatus.PENDING
            action.started_at = None
            action.completed_at = None
            action.result = None
            action.error = None
        self.action_order = []
        self.completed_actions = set()
        self.failed_actions = set()

# Exemplo de uso
planner = LogicPlanner()

# Adicionar ações com dependências
planner.add_action_simple(
    "coletar_dados", 
    "Coletar dados necessários para análise",
    estimated_time=2,
    priority=3
)

planner.add_action_simple(
    "analisar_dados",
    "Analisar os dados coletados",
    dependencies=["coletar_dados"],
    estimated_time=3,
    priority=2
)

planner.add_action_simple(
    "gerar_relatorio",
    "Gerar relatório com os resultados",
    dependencies=["analisar_dados"],
    estimated_time=1,
    priority=1
)

# Planejar e executar
try:
    plan_order = planner.plan()
    print("Ordem de execução:", plan_order)
    
    # Executar o plano
    results = planner.execute_plan()
    print("Resultado da execução:", results)
    
    # Ver status final
    status = planner.get_status()
    print("Status final:", status)
    
except Exception as e:
    print(f"Erro no planejamento: {e}")