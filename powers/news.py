import urllib.request
import json
import os


class News:
    """Notícias em tempo real via NewsAPI."""

    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY", "")

    def headlines(self, country="br", max_results=5):
        if not self.api_key:
            return {"error": "NEWS_API_KEY não configurada no .env"}

        try:
            url = f"https://newsapi.org/v2/top-headlines?country={country}&pageSize={max_results}&apiKey={self.api_key}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            articles = []
            for a in data.get("articles", []):
                articles.append({
                    "titulo": a.get("title", ""),
                    "fonte": a.get("source", {}).get("name", ""),
                    "descricao": a.get("description", ""),
                    "url": a.get("url", ""),
                })
            return {"headlines": articles}
        except Exception as e:
            return {"error": f"Falha ao buscar notícias: {str(e)}"}

    def search(self, query, max_results=5):
        if not self.api_key:
            return {"error": "NEWS_API_KEY não configurada no .env"}

        try:
            encoded = urllib.parse.quote(query)
            url = f"https://newsapi.org/v2/everything?q={encoded}&pageSize={max_results}&sortBy=publishedAt&apiKey={self.api_key}"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            articles = []
            for a in data.get("articles", []):
                articles.append({
                    "titulo": a.get("title", ""),
                    "fonte": a.get("source", {}).get("name", ""),
                    "descricao": a.get("description", ""),
                })
            return {"query": query, "results": articles}
        except Exception as e:
            return {"error": f"Falha na busca: {str(e)}"}