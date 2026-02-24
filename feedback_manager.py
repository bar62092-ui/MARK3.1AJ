import json
import os
import time

class FeedbackManager:
    def __init__(self, file_path='jarvis_feedback.json'):
        self.file_path = file_path
        self.corrections = self.load_corrections()

    def load_corrections(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def register_correction(self, user_input, last_response, correction_text):
        """Registra quando o usuário corrige o Jarvis."""
        entry = {
            "timestamp": time.ctime(),
            "user_input": user_input,
            "wrong_response": last_response,
            "correction": correction_text
        }
        self.corrections.append(entry)
        self.save_corrections()
        return f"Entendido, senhor. Protocolo de autoajuste ativado. Aprendi que para '{user_input}', a resposta correta envolve: {correction_text}."

    def save_corrections(self):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.corrections, f, indent=4, ensure_ascii=False)

jarvis_feedback = FeedbackManager()