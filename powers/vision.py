import base64
import os
import openai


class Vision:
    """Visão computacional — analisa imagens via GPT-4o Vision."""

    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))

    def analyze_image(self, image_path, question="O que você vê nesta imagem?"):
        """Analisa uma imagem local."""
        try:
            with open(image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")

            ext = image_path.split(".")[-1].lower()
            mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif"}.get(ext, "image/png")

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
                    ]
                }],
                max_tokens=500
            )
            return {"analysis": response.choices[0].message.content}
        except Exception as e:
            return {"error": f"Falha na análise: {str(e)}"}

    def analyze_url(self, url, question="O que você vê nesta imagem?"):
        """Analisa imagem por URL."""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": url}}
                    ]
                }],
                max_tokens=500
            )
            return {"analysis": response.choices[0].message.content}
        except Exception as e:
            return {"error": f"Falha na análise: {str(e)}"}