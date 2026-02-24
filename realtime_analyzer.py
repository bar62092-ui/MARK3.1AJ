import psutil
import time

class RealTimeAnalyzer:
    def __init__(self, services, brain):
        self.services = services
        self.brain = brain

    def analyze_system_capability(self, task_type):
        """Analisa se o hardware suporta a tarefa solicitada."""
        cpu_usage = psutil.cpu_percent()
        ram_usage = psutil.virtual_memory().percent
        
        if cpu_usage > 80 or ram_usage > 85:
            return f"Alerta: Recursos de hardware limitados (CPU: {cpu_usage}%, RAM: {ram_usage}%). Recomendo adiar tarefas de {task_type}."
        return f"Sistemas nominais. Capacidade total para processamento de {task_type}."

    def cross_reference_data(self, query):
        """Cruza uma busca na web com a análise do Brain Engine."""
        print(f"[Analyzer] Cruzando dados para: {query}")
        web_data = self.services.Web_Search(query)
        brain_analysis = self.brain.process_thought(query)
        
        return {
            "web_summary": web_data[:200] + "...",
            "neural_insight": brain_analysis,
            "system_impact": self.analyze_system_capability("Análise de Dados")
        }

# A instância será criada no server.py para receber as dependências