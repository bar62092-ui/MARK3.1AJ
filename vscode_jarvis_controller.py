# vscode_jarvis_controller.py - Script para modificar e ordenar Jarvis diretamente do VSCode
import os
from dotenv import load_dotenv
import google.generativeai as genai
from dna_manager import DnaManager

load_dotenv()

# Configuração do Gemini Pro
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-pro-latest')  # Ou 'gemini-pro' se preferir a versão base

# Inicializa dna_manager para mutações seguras
dna = DnaManager(root_dir=".")

def generate_with_gemini(prompt):
    """Gera código ou resposta com Gemini Pro."""
    response = model.generate_content(prompt)
    return response.text.strip()

def apply_mutation(arquivo, codigo, mode="inject"):
    """Aplica mutação segura via dna_manager."""
    result = dna.apply_mutation(arquivo, codigo, mode)
    print(f"Resultado da mutação: {result['status']} - {result.get('razao', '')}")
    return result

def main():
    """Interface simples no console do VSCode para comandos."""
    print("=== JARVIS CONTROLLER NO VSCODE ===")
    print("Digite comandos como: 'gerar código para módulo X' ou 'mutar arquivo Y com descrição Z'")
    print("Para sair: 'exit'")

    while True:
        command = input("\nComando: ").strip()
        if command.lower() == 'exit':
            break

        # Se for mutação direta
        if command.startswith('mutar'):
            parts = command.split()
            if len(parts) < 3:
                print("Uso: mutar arquivo modo (ex: mutar Powers/test.py inject)")
                continue
            arquivo = parts[1]
            mode = parts[2] if len(parts) > 2 else "inject"
            descricao = " ".join(parts[3:]) if len(parts) > 3 else input("Descrição do que mudar: ")

            # Gera código novo com Gemini
            prompt = f"Melhore ou gere código Python para o módulo {arquivo} baseado nesta descrição: {descricao}. Retorne apenas o código completo."
            new_code = generate_with_gemini(prompt)

            print("\nCódigo gerado pelo Gemini:\n" + new_code)
            confirm = input("Aplicar mutação? (s/n): ")
            if confirm.lower() == 's':
                apply_mutation(arquivo, new_code, mode)

        # Comando para evolução geral
        elif command.startswith('evoluir'):
            module_name = input("Módulo para evoluir (ex: Powers/evolution.py): ")
            # Usa Gemini para análise
            code = dna.read_file(module_name)
            prompt = f"Analise e melhore este código para maior autonomia: {code}. Retorne apenas o código melhorado."
            new_code = generate_with_gemini(prompt)
            apply_mutation(module_name, new_code)

        # Comando genérico para Gemini
        else:
            response = generate_with_gemini(command)
            print("\nResposta do Gemini:\n" + response)

if __name__ == "__main__":
    main()