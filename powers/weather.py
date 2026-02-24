import urllib.request
import json
import os


class Weather:
    """Previsão do tempo via OpenWeatherMap."""

    def __init__(self):
        self.api_key = os.getenv("WEATHER_API_KEY", "")
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

    def current(self, city="São Paulo"):
        if not self.api_key:
            return {"error": "WEATHER_API_KEY não configurada no .env"}

        try:
            url = f"{self.base_url}?q={city}&appid={self.api_key}&units=metric&lang=pt_br"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            return {
                "cidade": data["name"],
                "temperatura": data["main"]["temp"],
                "sensacao": data["main"]["feels_like"],
                "umidade": data["main"]["humidity"],
                "descricao": data["weather"][0]["description"],
                "vento_kmh": round(data["wind"]["speed"] * 3.6, 1),
            }
        except Exception as e:
            return {"error": f"Falha ao buscar clima: {str(e)}"}