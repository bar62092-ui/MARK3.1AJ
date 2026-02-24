import os
import openai


class Translator:
    """Tradução via GPT."""

    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))

    def translate(self, text, target_lang="en"):
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": f"Traduza o texto para {target_lang}. Responda APENAS com a tradução."},
                    {"role": "user", "content": text}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            return {"original": text, "translated": response.choices[0].message.content, "language": target_lang}
        except Exception as e:
            return {"error": f"Falha na tradução: {str(e)}"}