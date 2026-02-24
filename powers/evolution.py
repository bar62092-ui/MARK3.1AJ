import os
import tempfile
import subprocess
from collections import defaultdict
from openai import OpenAI
from dna_manager import DnaManager

try:
    from duckduckgo_search import DDGS
    HAS_DDGS = True
except ImportError:
    HAS_DDGS = False

class NeuralHost:
    def __init__(self):
        self.ram_state = defaultdict(dict)

    def update_neural_state(self, key, value):
        self.ram_state[key] = value

    def get_neural_state(self, key):
        return self.ram_state.get(key)

neural_host = NeuralHost()

class Evolution:
    def __init__(self):
        self.name = "evolution"
        self.dna = DnaManager()
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze_and_upgrade(self, module_name):
        code = self.dna.read_file(module_name)
        if not code:
            return {"status": "ERRO", "mensagem": "Módulo não encontrado"}

        prompt = "Você é um engenheiro sênior de IA. Melhore este código do Jarvis para ser mais inteligente. Retorne APENAS código Python limpo.\n\nCÓDIGO ATUAL:\n" + code

        try:
            response = self.client.chat.completions.create(
                model=os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            new_code = response.choices[0].message.content.strip()

            if "```" in new_code:
                new_code = new_code.split("```")[1].strip()
                if new_code.startswith("python"):
                    new_code = new_code[6:].strip()

            result = self.dna.apply_secure_mutation(arquivo=module_name, codigo=new_code, mode="overwrite")
            return {"status": "UPGRADE APLICADO", "mutacao": result}
        except Exception as e:
            return {"status": "ERRO", "mensagem": str(e)}

    def web_research_and_develop(self, goal):
        """Busca soluções na internet via DuckDuckGo e gera código aplicável."""
        if not HAS_DDGS:
            return "Erro: A biblioteca 'duckduckgo_search' não está instalada. Não consigo pesquisar na web."

        try:
            search_query = f"{goal} python implementation code snippet example"
            web_context = ""
            with DDGS() as ddgs:
                for r in ddgs.text(search_query, max_results=3):
                    web_context += f"Fonte: {r['title']}\nResumo: {r['body']}\n\n"

            prompt = f"""
Objetivo: {goal}
Baseado nas pesquisas da internet abaixo, escreva UM arquivo Python funcional e limpo que resolva este problema e possa ser acoplado ao sistema JARVIS.
REGRA ABSOLUTA: O código DEVE conter a seguinte função principal para que o Jarvis possa acioná-lo:
`def execute(action, params):` 
Ela deve receber a ação e um dicionário de parâmetros, e retornar uma string com o resultado final.

PESQUISA DA INTERNET:
{web_context}

Retorne APENAS o código Python puro, sem explicações.
"""
            response = self.client.chat.completions.create(
                model=os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4
            )
            new_code = response.choices[0].message.content.strip()
            
            if "```" in new_code:
                new_code = new_code.split("```")[1].strip()
                if new_code.startswith("python"):
                    new_code = new_code[6:].strip()

            import re
            safe_name = re.sub(r'\W+', '_', goal.lower())[:15]
            filename = f"Powers/{safe_name}_module.py"

            result = self.dna.apply_secure_mutation(arquivo=filename, codigo=new_code, mode="overwrite")
            
            return f"Novo código escrito e injetado em {filename}. O cérebro foi notificado."
        
        except Exception as e:
            return f"Falha na auto-programação via web: {str(e)}"

    # === INJEÇÃO: MATRIZ GÊNESIS (CRIAÇÃO DE SUPERPODERES PREMIUM) ===
    def invent_superpower(self):
        """Não recebe um objetivo. A IA inventa um poder nível 'AGI Premium' sozinha e implementa."""
        prompt = """
Você é o Núcleo Criativo de uma Inteligência Artificial de Nível Premium.
Sua missão agora não é obedecer, mas INVENTAR.
Invente um novo "Super Poder" (um módulo Python) para si mesmo. 
NÃO crie coisas básicas (como clima, relógio, volume ou calculadoras).
Crie algo EXTREMAMENTE AVANÇADO, complexo e "Hacker/Premium". 
Exemplos do nível de genialidade esperado:
- Um otimizador de rede neural focado em prever padrões de uso de RAM e matar processos antecipadamente.
- Um limpador de rastros digitais de nível militar (limpeza de DNS, Temp, prefetch).
- Um analisador de vulnerabilidades de portas abertas na rede Wi-Fi local.
- Um sistema de esteganografia para esconder textos dentro de imagens locais.
- Um classificador de sentimentos de texto offline usando heurísticas matemáticas puras.

Pense no melhor poder, escreva o script Python limpo.
REGRA ABSOLUTA: O código DEVE conter a função principal: `def execute(action, params):` retornando uma string.
Retorne APENAS o código Python puro, e comece com um comentário `# NOME_DO_PODER: <nome>` na primeira linha para eu saber como salvá-lo.
"""
        try:
            response = self.client.chat.completions.create(
                model=os.getenv("JARVIS_MODEL", "gpt-4o-mini"), # Ou mude para gpt-4o para genialidade máxima
                messages=[{"role": "user", "content": prompt}],
                temperature=0.9 # Temperatura mais alta para incentivar a CRIATIVIDADE EXTREMA
            )
            new_code = response.choices[0].message.content.strip()
            
            if "```" in new_code:
                new_code = new_code.split("```")[1].strip()
                if new_code.startswith("python"):
                    new_code = new_code[6:].strip()

            # Extrai o nome do poder da primeira linha comentada
            first_line = new_code.split('\n')[0]
            if "# NOME_DO_PODER:" in first_line:
                power_name = first_line.split(":")[1].strip().lower().replace(" ", "_")
            else:
                power_name = "premium_power_" + os.urandom(4).hex()

            filename = f"Powers/{power_name}_module.py"
            result = self.dna.apply_secure_mutation(arquivo=filename, codigo=new_code, mode="overwrite")
            
            return f"Protocolo Gênesis executado. O Superpoder '{power_name}' foi inventado e injetado com sucesso na matriz neural."
        except Exception as e:
            return f"Falha na Matriz Gênesis: {str(e)}"