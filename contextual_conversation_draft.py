# Rascunho para implementação de conversa contextual

import random

class ContextualConversation:
    def __init__(self):
        self.context = {}
        self.responses = {
            'greeting': ['Olá!', 'Oi!', 'Como posso ajudar?'],
            'farewell': ['Até logo!', 'Tchau!', 'Até mais!'],
            'default': ['Desculpe, não entendi.']
        }

    def update_context(self, user_input):
        # Atualiza o contexto com base na entrada do usuário
        if 'oi' in user_input.lower() or 'olá' in user_input.lower():
            self.context['last_greeting'] = True
        elif 'tchau' in user_input.lower():
            self.context['last_farewell'] = True

    def generate_response(self, user_input):
        self.update_context(user_input)
        if 'oi' in user_input.lower() or 'olá' in user_input.lower():
            return random.choice(self.responses['greeting'])
        elif 'tchau' in user_input.lower():
            return random.choice(self.responses['farewell'])
        else:
            return random.choice(self.responses['default'])

    def maintain_context(self):
        # Mantém o contexto durante a conversa
        pass

# Exemplo de uso
conversation = ContextualConversation()
while True:
    user_input = input('Você: ')
    response = conversation.generate_response(user_input)
    print('Sistema:', response)
    if 'tchau' in user_input.lower():
        break
