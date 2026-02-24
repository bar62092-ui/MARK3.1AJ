import os
import shutil
import datetime
import json
from pathlib import Path

class LabManager:
    def __init__(self, lab_dir="LAB", backup_dir="BACKUPS"):
        self.lab_dir = lab_dir
        self.backup_dir = backup_dir
        self.ensure_directories()
        
    def ensure_directories(self):
        """Criar diretórios necessários"""
        os.makedirs(self.lab_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        
    def create_power_template(self, power_name, description=""):
        """Criar template padrão para novo poder"""
        power_dir = os.path.join(self.lab_dir, power_name)
        os.makedirs(power_dir, exist_ok=True)
        
        # Template básico de poder
        template_content = f'''# {power_name.title()} Power
"""
{description}
"""

class {power_name.title()}Power:
    def __init__(self):
        self.name = "{power_name}"
        self.description = "{description}"
        
    def execute(self, action, **kwargs):
        """Executar ação do poder"""
        try:
            if action == "status":
                return self.get_status()
            elif action == "configure":
                return self.configure(**kwargs)
            else:
                return {{"error": f"Ação '{{action}}' não suportada"}}
        except Exception as e:
            return {{"error": str(e)}}
            
    def get_status(self):
        """Obter status do poder"""
        return {{"status": "ativo", "name": self.name}}
        
    def configure(self, **settings):
        """Configurar poder"""
        return {{"configured": True, "settings": settings}}

# Registro automático
POWER_CLASS = {power_name.title()}Power
'''
        
        # Criar arquivo principal do poder
        with open(os.path.join(power_dir, f"{power_name}_power.py"), "w", encoding="utf-8") as f:
            f.write(template_content)
            
        # Criar arquivo de configuração
        config_content = {
            "name": power_name,
            "version": "1.0.0",
            "created": datetime.datetime.now().isoformat(),
            "dependencies": [],
            "permissions": []
        }
        
        with open(os.path.join(power_dir, "config.json"), "w", encoding="utf-8") as f:
            json.dump(config_content, f, indent=2)
            
        # Criar README
        readme_content = f"""# {power_name.title()} Power

## Descrição
{description}

## Estrutura
- `{power_name}_power.py`: Implementação principal
- `config.json`: Configurações do poder
- `tests/`: Testes unitários (criar conforme necessário)

## Uso
```python
from {power_name}_power import {power_name.title()}Power
power = {power_name.title()}Power()
result = power.execute("status")
print(result)
```
"""
        with open(os.path.join(power_dir, "README.md"), "w", encoding="utf-8") as f:
            f.write(readme_content)
        
        return {"status": "sucesso", "power": power_name}