import requests
import json

class ExternalServices:
    def __init__(self):
        # Hugging Face - Usaremos um modelo público gratuito (ex: Mistral ou GPT-2)
        # Você pode obter um Token gratuito em huggingface.co se quiser aumentar o limite, 
        # mas por enquanto usaremos chamadas públicas quando possível.
        self.hf_api_url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
        self.headers = {"Authorization": "Bearer SEU_TOKEN_AQUI"} # Opcional para testes iniciais

    def WebSearch(self, query):
        """
        Realiza uma busca rápida no DuckDuckGo para obter respostas factuais.
        """
        print(f"[ExternalServices] Buscando na web por: {query}")
        try:
            url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # O DuckDuckGo retorna 'AbstractText' para fatos diretos
                if data.get("AbstractText"):
                    return data["AbstractText"]
                elif data.get("RelatedTopics") and len(data["RelatedTopics"]) > 0:
                    return data["RelatedTopics"][0].get("Text", "Não encontrei detalhes específicos.")
            return "Não consegui encontrar informações sobre isso no momento."
        except Exception as e:
            return f"Erro na busca web: {str(e)}"

    def ai_inference(self, prompt):
        """
        Usa modelos do Hugging Face para processar ou gerar texto complexo.
        """
        print(f"[ExternalServices] Solicitando inferência de IA para: {prompt[:50]}...")
        try:
            # Nota: Sem token, o limite é bem baixo. 
            # Recomendo criar uma conta gratuita no Hugging Face e colocar o token no self.headers
            payload = {"inputs": prompt, "parameters": {"max_new_tokens": 150}}
            response = requests.post(self.hf_api_url, headers=self.headers, json=payload, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and "generated_text" in result[0]:
                    return result[0]["generated_text"]
                return str(result)
            else:
                return f"A IA externa está ocupada ou requer Token (Status: {response.status_code})"
        except Exception as e:
            return f"Erro na inferência de IA: {str(e)}"

def get_weather(self, city="São Francisco de Itabapoana"):
        """
        Obtém o clima atual para São Francisco de Itabapoana-RJ.
        """
        try:
            # Coordenadas aproximadas de São Francisco de Itabapoana - RJ
            lat, lon = -21.47, -41.12 
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                temp = data["current_weather"]["temperature"]
                wind = data["current_weather"]["windspeed"]
                return f"Em {city}, a temperatura atual é de {temp}°C com ventos de {wind}km/h."
            return "Não consegui obter os dados meteorológicos agora, senhor."
        except Exception as e:
            return f"Erro ao consultar clima: {str(e)}"        """
        Obtém o clima atual usando a API gratuita Open-Meteo (sem chave necessária).
        """
        try:
            # Primeiro buscamos as coordenadas da cidade (Geocoding simplificado ou fixo)
            # Para este exemplo, usaremos coordenadas fixas de SP, mas pode ser expandido.
            lat, lon = -23.55, -46.63 
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                temp = data["current_weather"]["temperature"]
                wind = data["current_weather"]["windspeed"]
                return f"Em {city}, a temperatura atual é de {temp}°C com ventos de {wind}km/h."
            return "Não consegui obter os dados meteorológicos."
        except Exception as e:
            return f"Erro ao consultar clima: {str(e)}"

# Instância global para facilitar o uso
jarvis_services = ExternalServices()