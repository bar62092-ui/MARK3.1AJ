# LAB/planner_engine.py
import os
import json
import time
import threading
import datetime
from typing import List, Dict, Any, Optional, Callable

# Reimplemente Action/Planner simplificados mas robustos aqui para encapsular persistência e execução
class Action:
    def __init__(self, name: str, description: str = "", dependencies: List[str] = None,
                 estimated_time: int = 0, priority: int = 1, meta: Dict[str, Any] = None):
        self.name = name
        self.description = description
        self.dependencies = dependencies or []
        self.estimated_time = estimated_time
        self.priority = priority
        self.status = "pending"  # pending, in_progress, completed, failed
        self.created_at = time.time()
        self.started_at = None
        self.completed_at = None
        self.result = None
        self.error = None
        self.meta = meta or {}  # meta pode conter {"power": "nome", "action": "status", "params": {...}}

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "dependencies": self.dependencies,
            "estimated_time": self.estimated_time,
            "priority": self.priority,
            "status": self.status,
            "created_at": datetime.datetime.fromtimestamp(self.created_at).isoformat(),
            "started_at": datetime.datetime.fromtimestamp(self.started_at).isoformat() if self.started_at else None,
            "completed_at": datetime.datetime.fromtimestamp(self.completed_at).isoformat() if self.completed_at else None,
            "result": self.result,
            "error": self.error,
            "meta": self.meta
        }

class LogicPlanner:
    def __init__(self):
        self.actions: Dict[str, Action] = {}
        self.action_order: List[str] = []
        self.lock = threading.Lock()

    def add_action(self, action: Action):
        with self.lock:
            self.actions[action.name] = action

    def add_actions_from_list(self, actions: List[Dict[str, Any]]):
        for a in actions:
            action = Action(
                name=a.get("name"),
                description=a.get("description", ""),
                dependencies=a.get("dependencies", []),
                estimated_time=a.get("estimated_time", 0),
                priority=a.get("priority", 1),
                meta=a.get("meta", {})
            )
            self.add_action(action)

    def can_execute(self, name: str) -> bool:
        a = self.actions.get(name)
        if not a or a.status != "pending":
            return False
        for dep in a.dependencies:
            dep_action = self.actions.get(dep)
            if not dep_action or dep_action.status != "completed":
                return False
        return True

    def plan(self):
        """Gera ordem simples respeitando dependências e prioridade"""
        with self.lock:
            remaining = set(self.actions.keys())
            planned = []
            max_iter = len(self.actions) * 5 if self.actions else 1
            it = 0
            while remaining and it < max_iter:
                it += 1
                ready = [self.actions[n] for n in remaining if self.can_execute(n)]
                if not ready:
                    # se nenhum ready, pode haver ciclo ou dependência ausente
                    blocked = list(remaining)
                    raise Exception(f"Ações bloqueadas ou dependências não satisfeitas: {blocked}")
                # ordenar por prioridade
                ready_sorted = sorted(ready, key=lambda x: x.priority, reverse=True)
                for a in ready_sorted:
                    if a.name in remaining:
                        planned.append(a.name)
                        remaining.remove(a.name)
            if remaining:
                raise Exception(f"Não foi possível planejar todas ações: {remaining}")
            self.action_order = planned
            return planned

    def get_status(self):
        with self.lock:
            return {
                "total": len(self.actions),
                "actions": [a.to_dict() for a in self.actions.values()],
                "order": self.action_order
            }

class PlannerManager:
    def __init__(self, plans_dir: str = "LAB/plans", powers=None):
        self.plans_dir = plans_dir
        os.makedirs(self.plans_dir, exist_ok=True)
        self.planners: Dict[str, LogicPlanner] = {}  # name -> LogicPlanner
        self.threads: Dict[str, threading.Thread] = {}
        self.listeners: List[Callable[[Dict[str, Any]], None]] = []
        self.powers = powers  # instância de PowerManager (opcional)

    # ---------- Listeners / eventos ----------
    def add_listener(self, fn: Callable[[Dict[str, Any]], None]):
        if fn not in self.listeners:
            self.listeners.append(fn)

    def remove_listener(self, fn: Callable[[Dict[str, Any]], None]):
        if fn in self.listeners:
            self.listeners.remove(fn)

    def _emit(self, event: Dict[str, Any]):
        for fn in list(self.listeners):
            try:
                fn(event)
            except Exception:
                # evitar que um listener quebrado derrube o loop
                pass

    # ---------- Persistência ----------
    def _plan_path(self, name: str):
        safe = name.replace(" ", "_")
        return os.path.join(self.plans_dir, f"{safe}.json")

    def save_plan(self, name: str):
        planner = self.planners.get(name)
        if not planner:
            raise FileNotFoundError("Plano não existe")
        data = planner.get_status()
        path = self._plan_path(name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "name": name,
                "saved_at": datetime.datetime.now().isoformat(),
                "data": data
            }, f, indent=2, ensure_ascii=False)
        return path

    def load_plan(self, name: str):
        path = self._plan_path(name)
        if not os.path.exists(path):
            raise FileNotFoundError("Arquivo do plano não encontrado")
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        data = obj.get("data", {})
        planner = LogicPlanner()
        for a in data.get("actions", []):
            meta = a.get("meta", {})
            action = Action(
                name=a["name"],
                description=a.get("description", ""),
                dependencies=a.get("dependencies", []),
                estimated_time=a.get("estimated_time", 0),
                priority=a.get("priority", 1),
                meta=meta
            )
            # carregar status se necessário
            action.status = a.get("status", "pending")
            planner.add_action(action)
        planner.action_order = data.get("order", [])
        self.planners[name] = planner
        return planner

    def list_saved_plans(self) -> List[str]:
        files = []
        for f in os.listdir(self.plans_dir):
            if f.endswith(".json"):
                files.append(f[:-5])  # remove .json
        return files

    # ---------- Criação de planos ----------
    def create_plan(self, name: str, actions: List[Dict[str, Any]]):
        if name in self.planners:
            raise Exception("Plano com esse nome já existe em memória")
        planner = LogicPlanner()
        planner.add_actions_from_list(actions)
        self.planners[name] = planner
        # salvar imediatamente
        self.save_plan(name)
        self._emit({"type": "plan_created", "plan": name, "timestamp": datetime.datetime.now().isoformat()})
        return planner

    # ---------- Execução ----------
    def _default_executor(self, action: Action):
        """Executor default: tenta usar PowerManager se disponível, senão simula"""
        if self.powers:
            # meta pode conter fields: power, action, params
            power = action.meta.get("power")
            act = action.meta.get("action")
            params = action.meta.get("params", {})
            if power:
                try:
                    res = self.powers.execute(power, act or "status", **params)
                    return {"result": res}
                except Exception as e:
                    raise
        # Fallback: simula execução com sleep e retorna mensagem
        time.sleep(min(action.estimated_time or 1, 3))
        return {"result": f"Ação simulada '{action.name}' executada"}

    def start_plan(self, name: str, executor: Optional[Callable[[Action], Any]] = None):
        if name not in self.planners:
            # Tentar carregar do disco
            try:
                self.load_plan(name)
            except Exception as e:
                raise FileNotFoundError(f"Plano '{name}' não encontrado nem em memória nem em disco: {e}")

        if name in self.threads and self.threads[name].is_alive():
            raise Exception("Plano já em execução")

        planner = self.planners[name]

        def runner():
            try:
                # gerar ordem
                order = planner.plan()
                self._emit({"type": "plan_started", "plan": name, "order": order, "timestamp": datetime.datetime.now().isoformat()})
            except Exception as e:
                self._emit({"type": "plan_error", "plan": name, "error": str(e), "timestamp": datetime.datetime.now().isoformat()})
                return

            for act_name in planner.action_order:
                with planner.lock:
                    action = planner.actions.get(act_name)
                    if not action:
                        continue
                    # iniciar
                    action.status = "in_progress"
                    action.started_at = time.time()
                    self._emit({
                        "type": "action_started",
                        "plan": name,
                        "action": action.to_dict(),
                        "timestamp": datetime.datetime.now().isoformat()
                    })
                try:
                    exec_fn = executor or self._default_executor
                    result = exec_fn(action)
                    with planner.lock:
                        action.completed_at = time.time()
                        action.status = "completed"
                        action.result = result
                        self._emit({
                            "type": "action_completed",
                            "plan": name,
                            "action": action.to_dict(),
                            "timestamp": datetime.datetime.now().isoformat()
                        })
                except Exception as e:
                    with planner.lock:
                        action.completed_at = time.time()
                        action.status = "failed"
                        action.error = str(e)
                        self._emit({
                            "type": "action_failed",
                            "plan": name,
                            "action": action.to_dict(),
                            "error": str(e),
                            "timestamp": datetime.datetime.now().isoformat()
                        })
                    # dependendo da política, podemos abortar ou continuar. Aqui abortamos o plano.
                    self._emit({
                        "type": "plan_aborted",
                        "plan": name,
                        "reason": str(e),
                        "timestamp": datetime.datetime.now().isoformat()
                    })
                    return
            # final do plano
            self.save_plan(name)
            self._emit({"type": "plan_completed", "plan": name, "timestamp": datetime.datetime.now().isoformat()})

        t = threading.Thread(target=runner, daemon=True)
        self.threads[name] = t
        t.start()
        return True

    def get_plan_status(self, name: str):
        planner = self.planners.get(name)
        if not planner:
            # tentar carregar
            try:
                planner = self.load_plan(name)
            except Exception:
                return {"error": "Plano não encontrado"}
        return planner.get_status()