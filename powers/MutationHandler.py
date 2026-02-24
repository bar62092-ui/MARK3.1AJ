# Powers/MutationHandler.py - Módulo para gerenciar mutações via DnaManager

from dna_manager import DnaManager  # Importe do dna_manager.py (ajuste o path se necessário)

class MutationHandler:
    def __init__(self):
        self.dna = DnaManager(root_dir=".")  # Inicializa o DnaManager com o diretório raiz do projeto

    def handle_mutation(self, command):
        """
        Processa comandos de mutação. Exemplo de comando: 
        'mutate arquivo=example.py codigo=def new_func(): pass mode=inject'
        """
        # Parse simples do comando (pode melhorar com regex ou NLP depois)
        parts = command.split()
        if len(parts) < 4 or parts[0] != 'mutate':
            return "Comando inválido. Uso: mutate arquivo=ARQUIVO codigo=CODIGO mode=MODE"

        arquivo = None
        codigo = None
        mode = "overwrite"  # Default

        for part in parts[1:]:
            if part.startswith("arquivo="):
                arquivo = part.split("=")[1]
            elif part.startswith("codigo="):
                codigo = " ".join(parts[parts.index(part):])  # Pega o resto como código
                break  # Para após código
            elif part.startswith("mode="):
                mode = part.split("=")[1]

        if not arquivo or not codigo:
            return "Faltam parâmetros: arquivo e codigo."

        # Aplica a mutação usando DnaManager
        result = self.dna.apply_mutation(arquivo, codigo, mode=mode)
        return f"Resultado da mutação: {result['status']} - {result.get('razao', '')}"

# Exemplo de uso (para teste standalone)
if __name__ == "__main__":
    handler = MutationHandler()
    test_command = "mutate arquivo=test.py codigo=print('Hello from mutation!') mode=inject"
    print(handler.handle_mutation(test_command))