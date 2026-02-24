# proactive_engine.py
import threading
import time
import psutil
import queue

# Fila de eventos proativos (thread-safe)
_event_queue = queue.Queue()

# Estado interno para evitar múltiplas threads
_monitor_thread = None
_monitor_lock = threading.Lock()
_last_cpu_warn = 0
_last_battery_warn = 0

# Configurações (ajuste conforme desejar)
CPU_THRESHOLD = 85         # % CPU para alertar
CPU_COOLDOWN = 60         # segundos entre alertas de CPU
BATTERY_THRESHOLD = 20    # % bateria para alertar
BATTERY_COOLDOWN = 300    # segundos entre alertas de bateria
POLL_INTERVAL = 5         # segundos entre checagens regulares


def _monitor_loop():
    """Loop contínuo que verifica métricas do sistema e enfileira eventos proativos."""
    global _last_cpu_warn, _last_battery_warn
    while True:
        try:
            # CPU
            cpu = psutil.cpu_percent(interval=1)
            if cpu >= CPU_THRESHOLD:
                now = time.time()
                if now - _last_cpu_warn > CPU_COOLDOWN:
                    _last_cpu_warn = now
                    msg = f"Atenção: uso de CPU elevado ({cpu:.0f}%). Considere verificar processos."
                    _event_queue.put({"type": "proactive", "message": msg, "meta": {"cpu": cpu}})
            
            # Memória
            ram = psutil.virtual_memory().percent
            if ram >= 90:
                # alerta de memória sem cooldown agressivo (usa CPU cooldown)
                msg = f"Alerta: uso de RAM muito alto ({ram:.0f}%). Pode causar lentidão."
                _event_queue.put({"type": "proactive", "message": msg, "meta": {"ram": ram}})

            # Bateria (se aplicável)
            try:
                battery = psutil.sensors_battery()
                if battery is not None:
                    percent = battery.percent
                    plugged = battery.power_plugged
                    if (not plugged) and percent <= BATTERY_THRESHOLD:
                        now = time.time()
                        if now - _last_battery_warn > BATTERY_COOLDOWN:
                            _last_battery_warn = now
                            msg = f"Bateria baixa: {percent:.0f}%. Conecte à energia para evitar desligamento."
                            _event_queue.put({"type": "proactive", "message": msg, "meta": {"battery": percent}})
            except Exception:
                # Alguns sistemas não suportam sensors_battery; ignora silenciosamente
                pass

            # (Você pode inserir aqui outras verificações: serviços, temperatura, falhas, etc.)

        except Exception as e:
            # Não deixe a thread morrer por causa de qualquer exceção
            try:
                _event_queue.put({"type": "error", "message": f"Erro no motor proativo: {e}"})
            except Exception:
                pass

        time.sleep(POLL_INTERVAL)


def start_monitoring():
    """
    Inicia a thread de monitoramento em background (daemon).
    É seguro chamá-lo múltiplas vezes — a thread só é iniciada uma vez.
    """
    global _monitor_thread
    with _monitor_lock:
        if _monitor_thread is None or not _monitor_thread.is_alive():
            _monitor_thread = threading.Thread(target=_monitor_loop, daemon=True)
            _monitor_thread.start()


def get_next_event():
    """
    Retorna o próximo evento da fila, ou None se não houver.
    Use essa função de forma não-bloqueante no SSE do server.py.
    """
    try:
        return _event_queue.get_nowait()
    except queue.Empty:
        return None


def check_system_events():
    """
    Checagem rápida e síncrona (one-shot) para uso imediato no handle_chat.
    Retorna uma mensagem (string) ou None.
    """
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        if cpu >= CPU_THRESHOLD:
            return f"Atenção imediata: CPU em {cpu:.0f}%."
        ram = psutil.virtual_memory().percent
        if ram >= 90:
            return f"Atenção imediata: RAM em {ram:.0f}%. Pode haver lentidão."
        # bateria (one-shot)
        try:
            battery = psutil.sensors_battery()
            if battery and (not battery.power_plugged) and battery.percent <= BATTERY_THRESHOLD:
                return f"Bateria crítica: {battery.percent:.0f}%."
        except Exception:
            pass
    except Exception:
        # Em caso de erro, não interrompe a conversa
        return None

    return None