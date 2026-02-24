import threading
import time
from datetime import datetime, timedelta


class Scheduler:
    """Agendador de tarefas e lembretes."""

    def __init__(self):
        self.reminders = []
        self.pending_alerts = []
        self._running = True
        self._thread = threading.Thread(target=self._check_loop, daemon=True)
        self._thread.start()

    def add_reminder(self, message, minutes_from_now):
        """Agenda um lembrete."""
        trigger_time = datetime.now() + timedelta(minutes=minutes_from_now)
        reminder = {
            "message": message,
            "trigger": trigger_time.isoformat(),
            "triggered": False
        }
        self.reminders.append(reminder)
        return {
            "status": "Lembrete agendado.",
            "message": message,
            "trigger": trigger_time.strftime("%H:%M:%S")
        }

    def list_reminders(self):
        active = [r for r in self.reminders if not r["triggered"]]
        return {"reminders": active}

    def get_alerts(self):
        """Retorna alertas pendentes e limpa a fila."""
        alerts = list(self.pending_alerts)
        self.pending_alerts.clear()
        return {"alerts": alerts}

    def _check_loop(self):
        while self._running:
            now = datetime.now()
            for r in self.reminders:
                if not r["triggered"]:
                    trigger = datetime.fromisoformat(r["trigger"])
                    if now >= trigger:
                        r["triggered"] = True
                        self.pending_alerts.append({
                            "type": "reminder",
                            "message": r["message"],
                            "time": now.strftime("%H:%M:%S")
                        })
            time.sleep(5)