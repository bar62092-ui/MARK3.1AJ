import os
import json
import shutil
from datetime import datetime
from openai import OpenAI
from dna_manager import DnaManager

class LearningModule:
    """Motor de Aprendizado e Auto-Reparo com Protocolo de Reversão (Rollback)."""
    
    def __init__(self, root_dir="."):
        self.dna = DnaManager(root_dir=root_dir)
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.bugs_file = "bugs.log"
        self.backup_dir = "data/backups"
        
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)

    def create_checkpoint(self, file_path):
        """Cria um ponto de restauração antes de uma mutação arriscada."""
        if os.path.exists(file_path):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.basename(file_path)
            backup_path = os.path.join(self.backup_dir, f"{timestamp}_{filename}.bak")
            shutil.copy2(file_path, backup_path)
            return backup_path
        return None

    def rollback(self, file_path):
        """Localiza o último backup válido e restaura o sistema após um erro fatal."""
        filename = os.path.basename(file_path)
        backups = sorted(
            [f for f in os.listdir(self.backup_dir) if f.endswith(f"_{filename}.bak")],
            reverse=True
        )
        
        if backups:
            last_backup = os.path.join(self.backup_dir, backups[0])
            shutil.copy2(last_backup, file_path)
            # Remove o backup que falhou para não entrar em loop
            os.remove(last_backup)
            return True
        return False

    def monitor_and_fix(self):
        """Verifica bugs e decide entre Reparar ou Voltar Atrás."""
        if not os.path.exists(self.bugs_file):
            return "Estabilidade confirmada."

        with open(self.bugs_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        if not lines: return "Log limpo."

        last_bug = lines[-1]
        import re
        match = re.search(r'Powers/\w+\.py|LAB/\w+\.py|server\.py', last_bug)
        
        if match:
            target_file = match.group()
            print(f"[ALGORITMO] Falha crítica detectada em {target_file}. Iniciando recuperação.")
            
            # Tenta reparar 1 vez. Se falhar de novo, volta atrás (Rollback).
            if "REPAIR_ATTEMPTED" in last_bug:
                if self.rollback(target_file):
                    return f"Reparo falhou. Sistema executou ROLLBACK para {target_file}."
            
            return self.repair_module(target_file, last_bug)
        
        return "Erro externo detectado. Nenhuma ação de arquivo necessária."

    def repair_module(self, file_path, error_msg):
        """Tenta consertar o código usando inteligência premium."""
        # Antes de mexer, garante o checkpoint
        self.create_checkpoint(file_path)
        
        original_code = self.dna.read_file(file_path)
        prompt = f"O arquivo {file_path} deu erro: {error_msg}. Corrija o código Python abaixo integralmente. Retorne apenas o código."
        
        try:
            response = self.client.chat.completions.create(
                model=os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": f"{prompt}\n\n{original_code}"}],
                temperature=0.2
            )
            fixed = response.choices[0].message.content.strip()
            if "```" in fixed: fixed = fixed.split("```")[1].replace("python", "").strip()

            self.dna.apply_mutation(file_path, fixed, mode="overwrite")
            
            # Marca que tentamos reparar para o próximo monitoramento saber
            with open(self.bugs_file, "a") as f:
                f.write(f"REPAIR_ATTEMPTED on {file_path}\n")
                
            return f"Mutação de reparo aplicada em {file_path}."
        except:
            self.rollback(file_path)
            return "Falha na IA. Rollback executado por segurança."

    def execute(self, action, params):
        if action == "auto_fix": return self.monitor_and_fix()
        return "Comando de aprendizado inválido."