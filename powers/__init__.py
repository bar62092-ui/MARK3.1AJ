"""JARVIS Powers — Sistema de plugins."""

from .system_monitor import SystemMonitor
from .WebSearch import WebSearch
from .weather import Weather
from .news import News
from .memory_bank import MemoryBank
from .scheduler import Scheduler
from .email_sender import EmailSender
from .media_control import MediaControl
from .vision import Vision
from .diagnostics import Diagnostics
from .translator import Translator
from .evolution import Evolution


class PowerManager:
    """Gerencia todos os poderes do JARVIS."""

    def __init__(self):
        self.powers = {}
        self.powers["evolution"] = Evolution()
        self._load_all()

    def _load_all(self):
        self.powers["system"] = SystemMonitor()
        self.powers["search"] = WebSearch()
        self.powers["weather"] = Weather()
        self.powers["news"] = News()
        self.powers["memory"] = MemoryBank()
        self.powers["scheduler"] = Scheduler()
        self.powers["email"] = EmailSender()
        self.powers["media"] = MediaControl()
        self.powers["vision"] = Vision()
        self.powers["diagnostics"] = Diagnostics()
        self.powers["translator"] = Translator()

    def get(self, name):
        return self.powers.get(name)

    def list_powers(self):
        return list(self.powers.keys())

    def execute(self, power_name, action, **kwargs):
        power = self.powers.get(power_name)
        if not power:
            return {"error": f"Poder '{power_name}' não encontrado."}
        method = getattr(power, action, None)
        if not method:
            return {"error": f"Ação '{action}' não existe em '{power_name}'."}
        try:
            return method(**kwargs)
        except Exception as e:
            return {"error": f"Erro ao executar {power_name}.{action}: {str(e)}"}