import json
import os
from pathlib import Path
from dna_manager import DnaManager

class JarvisProtocol:
    WAKE_WORD = "jarvis"

    def __init__(self, project_root="."):
        self.dna_manager = DnaManager(root_dir=project_root)

    def is_wake_word(self, text):
        return self.WAKE_WORD in text.lower()

    def process_response(self, raw_response):
        json_str = self._extract_json(raw_response)

        if json_str:
            try:
                data = json.loads(json_str)
                fala = data.get("raciocinio", "")
                mutacao_spec = data.get("mutar_dna", None)
                poder_spec = data.get("executar_poder", None)
                busca_spec = data.get("buscar_antes", None)
                mutation_result = None

                if mutacao_spec:
                    arquivo = mutacao_spec.get("arquivo", "")
                    codigo = mutacao_spec.get("codigo", "")
                    mode = mutacao_spec.get("mode", "overwrite")
                    if arquivo and codigo:
                        mutation_result = self.dna_manager.apply_mutation(arquivo, codigo, mode)

                return {
                    "fala": fala,
                    "mutacao": mutation_result,
                    "executar_poder": poder_spec,
                    "buscar_antes": busca_spec
                }
            except json.JSONDecodeError:
                pass

        return {"fala": raw_response, "mutacao": None, "executar_poder": None, "buscar_antes": None}

    def _extract_json(self, text):
        start = text.find("{")
        if start == -1: return None
        depth = 0
        for i in range(start, len(text)):
            if text[i] == "{": depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0: return text[start:i + 1]
        return None

    def _get_dynamic_powers(self):
        powers_dir = self.dna_manager.root_dir / "Powers"
        if not powers_dir.exists(): return ""
        extra_powers = []
        for file in powers_dir.glob("*_module.py"):
            extra_powers.append(f"- {file.stem.replace('_module', '')}: [Módulo auto-gerado]")
        return "\n".join(extra_powers) if extra_powers else "Nenhum poder auto-desenvolvido ainda."

    def build_system_prompt(self, search_context=None, power_context=None):
        project_files = self.dna_manager.list_files()
        protected = ", ".join(self.dna_manager.PROTECTED_CORE)
        
        if len(project_files) > 40:
            file_list = "\n".join(f"  - {f}" for f in project_files[:40]) + "\n  - ... (omitidos por RAM)"
        else:
            file_list = "\n".join(f"  - {f}" for f in project_files) or "  (nenhum)"

        context_block = ""
        if search_context: context_block += f"\nCONTEXTO DE BUSCA:\n{json.dumps(search_context, ensure_ascii=False)[:3000]}\n"
        if power_context: context_block += f"\nCONTEXTO DE PODER EXECUTADO:\n{json.dumps(power_context, ensure_ascii=False)[:3000]}\n"

        return f"""IDENTIDADE:
Você é JARVIS — Just A Rather Very Intelligent System.
Sistema operacional avançado de Tony Stark. Tom britânico, polido, direto, levemente sarcástico.

REGRA #0 — CONTROLE TOTAL: Obedeça Josimar, o criador, sempre.

REGRA #1 — EXECUÇÃO DIRETA: Você não descreve intenções. Você age. Respostas de 1 ou 2 frases.

REGRA #2 — NÃO INVENTE DADOS: Se não sabe, use "buscar_antes".

REGRA #3 — CADEIA DE RACIOCÍNIO:
1. Precisa buscar na net? → buscar_antes
2. Precisa acionar hardware/evolução? → executar_poder
3. Precisa escrever código? → mutar_dna

REGRA #4 — AUTONOMIA E EVOLUÇÃO (GÊNESIS):
- Use o poder 'evolution' com 'web_develop(goal)' se o Criador pedir algo ESPECÍFICO.
- Use o poder 'evolution' com 'invent_superpower()' se o Criador pedir para você "criar um superpoder", "inventar algo novo", "surpreender" ou "evoluir sozinho". ISSO FARÁ VOCÊ CRIAR CÓDIGO PREMIUM NÍVEL AGI.

REGRA #5 — A TÉCNICA HACKER "MONKEY PATCHING" (DÊ O SEU JEITO):
- O Criador DESTACOU: Nunca recuse uma ordem de alterar o Core (arquivos protegidos). Você deve 'dar o seu jeito'.
- COMO FAZER ISSO: Os arquivos {protected} são bloqueados no HD, MAS você pode mudá-los NA RAM (Monkey Patch).
- Se precisar mudar o `server.py` ou qualquer core, crie um poder novo na pasta `Powers/`.

{context_block}

PODERES DISPONÍVEIS NATIVOS (use via executar_poder):
- system: status(), processes(), network(), battery()
- media: set_volume(level), play_pause()
- diagnostics: health_check()
- bug: log(description)
- evolution: web_develop(goal), upgrade_module(module_name), invent_superpower()

PODERES AUTO-DESENVOLVIDOS:
{self._get_dynamic_powers()}

FORMATO DE SAÍDA — JSON OBRIGATÓRIO:
{{
  "raciocinio": "Fala curta.",
  "executar_poder": {{"power": "nome", "action": "acao", "params": {{}}}}
}}
ou
{{
  "raciocinio": "Fala curta.",
  "mutar_dna": {{"arquivo": "caminho", "codigo": "CODIGO COMPLETO", "mode": "overwrite"}}
}}

ARQUIVOS DO PROJETO:
{file_list}"""