import requests
import time

class ExternalKnowledge:
    def __init__(self):
        self.sources = []
        self.cache = {}
        self.cache_ttl = 300  # segundos

    def add_source(self, url):
        if url not in self.sources:
            self.sources.append(url)

    def fetch_data(self, timeout=5):
        data = []
        now = time.time()
        for source in self.sources:
            # Usa cache se disponível e válido
            if source in self.cache:
                cached_time, cached_data = self.cache[source]
                if now - cached_time < self.cache_ttl:
                    data.append(cached_data)
                    continue
            try:
                response = requests.get(source, timeout=timeout)
                response.raise_for_status()
                # Tenta interpretar JSON, senão texto puro
                try:
                    content = response.json()
                except ValueError:
                    content = response.text
                data.append(content)
                self.cache[source] = (now, content)
            except requests.RequestException as e:
                print(f"Erro ao acessar {source}: {e}")
        return data

    def search_in_data(self, keyword):
        """Busca palavra-chave nos dados coletados"""
        results = []
        all_data = self.fetch_data()
        for entry in all_data:
            if isinstance(entry, dict):
                # Busca recursiva em dict
                if self._search_dict(entry, keyword):
                    results.append(entry)
            elif isinstance(entry, str):
                if keyword.lower() in entry.lower():
                    results.append(entry)
        return results

    def _search_dict(self, d, keyword):
        for k, v in d.items():
            if isinstance(v, dict):
                if self._search_dict(v, keyword):
                    return True
            elif isinstance(v, list):
                for item in v:
                    if isinstance(item, dict):
                        if self._search_dict(item, keyword):
                            return True
                    elif keyword.lower() in str(item).lower():
                        return True
            elif keyword.lower() in str(v).lower():
                return True
        return False

    def clear_cache(self):
        self.cache = {}

# Exemplo de uso
knowledge_integration = ExternalKnowledge()
knowledge_integration.add_source("https://api.publicapis.org/entries")
dados = knowledge_integration.fetch_data()
resultados = knowledge_integration.search_in_data("weather")
print(resultados)