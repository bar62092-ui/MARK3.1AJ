import datetime

class DialogueEngine:
    def __init__(self):
        self.sessions = {}

    def process_interaction(self, user_id, user_text):
        # Recupera o estado da sessão ou cria um novo
        session = self.sessions.get(user_id, {"state": "IDLE", "last_topic": None})
        
        # Lógica de Decisão de Diálogo
        response = ""
        
        # Exemplo de fluxo: Se o JARVIS estava esperando uma confirmação
        if session["state"] == "AWAITING_CONFIRMATION":
            if "sim" in user_text.lower() or "pode" in user_text.lower():
                response = f"Entendido. Executando ação relacionada a {session['last_topic']}."
                session["state"] = "IDLE"
            else:
                response = "Operação cancelada. Algo mais em que posso ajudar?"
                session["state"] = "IDLE"
        
        # Fluxo Normal: Identificação de Intenção
        else:
            response, next_state, topic = self.analyze_intent(user_text)
            session["state"] = next_state
            session["last_topic"] = topic

        self.sessions[user_id] = session
        return response

    def analyze_intent(self, text):
        """
        Simula a análise de intenção. 
        Em um cenário real, aqui integraria com NLP (Prioridade 6 do task.txt).
        """
        text = text.lower()
        if "agendar" in text or "lembre" in text:
            return "Com certeza. Qual o horário e o assunto do compromisso?", "AWAITING_DETAILS", "agenda"
        
        if "status" in text or "sistema" in text:
            return "O sistema está operando normalmente. Deseja que eu realize um diagnóstico completo?", "AWAITING_CONFIRMATION", "diagnostico"
        
        # Resposta padrão com iniciativa de diálogo
        return "Processado. Gostaria de detalhar mais sobre isso ou passar para outra tarefa?", "IDLE", None

jarvis_dialogue = DialogueEngine()