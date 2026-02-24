import os
import platform
import psutil
import subprocess
import importlib
import sys
from pathlib import Path
from datetime import datetime

class PowerManager:
    def __init__(self):
        self.os_type = platform.system()
        self.boot_time = datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")

        # Garante caminhos absolutos na memória do Python
        self.powers_dir = str(Path(__file__).resolve().parent)
        self.root_dir = str(Path(__file__).resolve().parent.parent)
        
        if self.powers_dir not in sys.path:
            sys.path.append(self.powers_dir)
        if self.root_dir not in sys.path:
            sys.path.append(self.root_dir)

    def execute_power(self, power_spec):
        if not power_spec or not isinstance(power_spec, dict):
            return {"status": "ERRO", "resultado": "Especificação de poder inválida."}

        power = power_spec.get("power")
        action = power_spec.get("action")
        params = power_spec.get("params", {})

        try:
            if power == "system":
                resultado = self._power_system(action, params)
            elif power == "media":
                resultado = self._power_media(action, params)
            elif power == "diagnostics":
                resultado = self._power_diagnostics(action, params)
            elif power == "bug":
                resultado = self._power_bug(action, params)
            elif power == "evolution":
                resultado = self._power_evolution(action, params)
            else:
                # === CARREGAMENTO DINÂMICO BLINDADO ===
                module_name = f"{power}_module"
                try:
                    # Injeta o caminho na veia de novo caso a thread tenha esquecido
                    if self.powers_dir not in sys.path:
                        sys.path.append(self.powers_dir)
                        
                    mod = importlib.import_module(module_name)
                    importlib.reload(mod) 
                    
                    if hasattr(mod, "execute"):
                        resultado = mod.execute(action, params)
                    else:
                        resultado = f"Módulo '{module_name}' encontrado, mas falta a função 'execute(action, params)'."
                except ImportError as ie:
                    resultado = f"Poder '{power}' não é nativo e falhou ao carregar '{module_name}.py': {ie}"

            return {"status": "SUCESSO", "power": power, "action": action, "resultado": resultado}

        except Exception as e:
            return {"status": "FALHA", "power": power, "action": action, "erro": str(e)}

    def _power_system(self, action, params):
        if action == "status":
            cpu = psutil.cpu_percent(interval=0.1)
            ram = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            return f"OS: {self.os_type} | CPU: {cpu}% | RAM Livre: {ram.available // (1024**2)}MB de {ram.total // (1024**2)}MB | Disco Uso: {disk.percent}%"
        elif action == "processes":
            procs = sorted(psutil.process_iter(['name', 'memory_percent']), key=lambda p: p.info['memory_percent'], reverse=True)[:5]
            proc_list = ", ".join([f"{p.info['name']} ({p.info['memory_percent']:.1f}%)" for p in procs if p.info['name']])
            return f"Top 5 Processos (RAM): {proc_list}"
        elif action == "network":
            net = psutil.net_io_counters()
            return f"Rede -> Enviado: {net.bytes_sent // (1024**2)}MB | Recebido: {net.bytes_recv // (1024**2)}MB"
        elif action == "battery":
            if not hasattr(psutil, "sensors_battery"):
                return "Sensor bateria não suportado."
            bat = psutil.sensors_battery()
            if bat:
                return f"Bateria: {bat.percent}% ({'Conectado' if bat.power_plugged else 'Desconectado'})"
            return "Nenhuma bateria detectada."
        return f"Ação '{action}' desconhecida."

    def _power_media(self, action, params):
        if action == "set_volume" and self.os_type == "Windows":
            level = params.get("level", 50)
            vbs_code = f"set oShell = CreateObject(\"WScript.Shell\")\npass = {level} / 2\nFor i = 1 to 50\noShell.SendKeys(chr(&hAE))\nNext\nFor i = 1 to pass\noShell.SendKeys(chr(&hAF))\nNext"
            try:
                with open("vol.vbs", "w") as f:
                    f.write(vbs_code)
                os.system("cscript //nologo vol.vbs")
                os.remove("vol.vbs")
                return f"Volume em {level}%."
            except Exception as e:
                return f"Erro volume: {e}"
                
        elif action == "play_pause" and self.os_type == "Windows":
            vbs_code = "set oShell = CreateObject(\"WScript.Shell\")\noShell.SendKeys(chr(&hB3))"
            try:
                with open("play.vbs", "w") as f:
                    f.write(vbs_code)
                os.system("cscript //nologo play.vbs")
                os.remove("play.vbs")
                return "Play/Pause enviado."
            except Exception as e:
                return f"Erro mídia: {e}"
                
        return f"Ação '{action}' desconhecida ou SO não suportado."

def _power_diagnostics(self, action, params):
        if action == "health_check":
            # Aciona o aprendizado automático em background
            try:
                from LAB.learning_module import LearningModule
                learner = LearningModule()
                reparo = learner.monitor_and_fix()
                print(f"[DIAGNOSTIC] Learning check: {reparo}")
            except:
                pass
                
            status = "SAUDÁVEL"
            if psutil.cpu_percent(interval=0.1) > 85: status = "ALERTA_CPU"
            # ... resto do código ...        if action == "health_check":
            status = "SAUDÁVEL"
            if psutil.cpu_percent(interval=0.1) > 85: 
                status = "ALERTA_CPU"
            if psutil.virtual_memory().percent > 90: 
                status = "ALERTA_RAM"
            return f"Status: {status}. Uptime: {self.boot_time}."
        return f"Ação '{action}' desconhecida."

def _power_bug(self, action, params):
        if action == "log":
            description = params.get("description", "Comando não executado.")
            try:
                with open("bugs.log", "a", encoding="utf-8") as f:
                    f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] PENDÊNCIA/BUG: {description}\n")
                return f"Salvo no bugs.log: {description}"
            except Exception as e:
                return f"Erro no log: {e}"
        return f"Ação '{action}' desconhecida."


def _power_evolution(self, action, params):
        try:
            # Re-força o caminho para evitar 'No module named evolution'
            if self.powers_dir not in sys.path:
                sys.path.append(self.powers_dir)
                
            import evolution
            importlib.reload(evolution)
            evo = evolution.Evolution()
        except Exception as e:
            return f"Erro crítico ao carregar motor de Evolução: {str(e)}"

        if action == "web_develop":
            goal = params.get("goal", "Melhorar sistema")
            return evo.web_research_and_develop(goal)
        elif action == "upgrade_module":
            return evo.analyze_and_upgrade(params.get("module_name"))
        elif action == "invent_superpower":
            return evo.invent_superpower()
            
        return f"Ação '{action}' desconhecida para 'evolution'."