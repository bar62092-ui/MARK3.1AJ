import os
import ast
from pathlib import Path


class Diagnostics:
    """Auto-diagnóstico e verificação de saúde do JARVIS."""

    def __init__(self, root_dir="."):
        self.root_dir = Path(root_dir)

    def health_check(self):
        """Verifica se todos os arquivos vitais existem e são válidos."""
        vital_files = [
            "dna_manager.py",
            "jarvis_protocol.py",
            "server.py",
            "main.py",
            "templates/index.html",
            "static/style.css",
            "static/script.js",
        ]

        report = {"status": "HEALTHY", "files": {}, "errors": []}

        for f in vital_files:
            path = self.root_dir / f
            if path.exists():
                size = path.stat().st_size
                report["files"][f] = {"exists": True, "size_bytes": size}

                # Validar Python
                if f.endswith(".py"):
                    try:
                        ast.parse(path.read_text(encoding="utf-8"))
                        report["files"][f]["syntax"] = "OK"
                    except SyntaxError as e:
                        report["files"][f]["syntax"] = f"ERRO linha {e.lineno}"
                        report["errors"].append(f"{f}: erro de sintaxe")
                        report["status"] = "DEGRADED"
            else:
                report["files"][f] = {"exists": False}
                report["errors"].append(f"{f}: ARQUIVO AUSENTE")
                report["status"] = "CRITICAL"

        # Verificar .env
        env_path = self.root_dir / ".env"
        if env_path.exists():
            content = env_path.read_text()
            report["env"] = {
                "OPENAI_API_KEY": "OPENAI_API_KEY" in content,
                "WEATHER_API_KEY": "WEATHER_API_KEY" in content,
                "NEWS_API_KEY": "NEWS_API_KEY" in content,
            }
        else:
            report["env"] = {"status": ".env não encontrado"}
            report["errors"].append(".env ausente")

        return report

    def check_dependencies(self):
        """Verifica se as bibliotecas necessárias estão instaladas."""
        deps = {
            "flask": False,
            "openai": False,
            "psutil": False,
            "dotenv": False,
        }
        for dep in deps:
            try:
                mod = dep if dep != "dotenv" else "dotenv"
                __import__(mod)
                deps[dep] = True
            except ImportError:
                deps[dep] = False

        missing = [d for d, ok in deps.items() if not ok]
        return {"dependencies": deps, "missing": missing}