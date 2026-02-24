import urllib.request
import urllib.parse
import json
import re


class WebSearch:
    """Pesquisa web REAL — scraping DuckDuckGo HTML + fallback Google."""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    def search(self, query, max_results=5):
        """Busca principal — tenta DuckDuckGo HTML, fallback Google."""
        results = self._search_duckduckgo_html(query, max_results)

        if not results:
            results = self._search_google_scrape(query, max_results)

        if not results:
            results = self._search_duckduckgo_api(query, max_results)

        if results:
            return {"query": query, "results": results}
        return {"query": query, "results": [], "note": "Sem resultados. Tente reformular a busca."}

    def fetch_page(self, url, max_chars=3000):
        """Busca o conteúdo de texto de uma página web."""
        try:
            req = urllib.request.Request(url, headers=self.HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            # Remove scripts, styles, tags
            text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()

            # Remove lixo comum
            for noise in ['Cookie', 'cookie', 'privacy policy', 'Accept all', 'JavaScript']:
                text = text.replace(noise, '')

            return {"url": url, "content": text[:max_chars], "chars": len(text[:max_chars])}

        except Exception as e:
            return {"error": f"Falha ao acessar {url}: {str(e)}"}

    def deep_search(self, query, max_results=3):
        """Busca + lê o conteúdo das páginas encontradas."""
        search_results = self.search(query, max_results)

        if "error" in search_results:
            return search_results

        enriched = []
        for r in search_results.get("results", [])[:max_results]:
            url = r.get("url", "")
            if url and url.startswith("http"):
                page = self.fetch_page(url, max_chars=2000)
                r["page_content"] = page.get("content", "")
            enriched.append(r)

        return {"query": query, "results": enriched, "depth": "deep"}

    # ==================== ENGINES ====================

    def _search_duckduckgo_html(self, query, max_results):
        """Scraping do DuckDuckGo HTML — resultados reais."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://html.duckduckgo.com/html/?q={encoded}"
            req = urllib.request.Request(url, headers=self.HEADERS)

            with urllib.request.urlopen(req, timeout=15) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            results = []

            # Extrai resultados do HTML do DDG
            # Padrão: <a class="result__a" href="...">título</a>
            # Snippet: <a class="result__snippet" ...>texto</a>
            links = re.findall(
                r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
                html, re.DOTALL
            )
            snippets = re.findall(
                r'<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
                html, re.DOTALL
            )

            for i, (link, title) in enumerate(links[:max_results]):
                # Limpa HTML das tags
                clean_title = re.sub(r'<[^>]+>', '', title).strip()
                clean_snippet = ""
                if i < len(snippets):
                    clean_snippet = re.sub(r'<[^>]+>', '', snippets[i]).strip()

                # DDG redireciona — extrai URL real
                real_url = link
                if "uddg=" in link:
                    match = re.search(r'uddg=([^&]+)', link)
                    if match:
                        real_url = urllib.parse.unquote(match.group(1))

                if clean_title:
                    results.append({
                        "title": clean_title,
                        "text": clean_snippet,
                        "url": real_url
                    })

            return results

        except Exception:
            return []

    def _search_google_scrape(self, query, max_results):
        """Fallback — scraping básico do Google."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://www.google.com/search?q={encoded}&hl=pt-BR&num={max_results}"
            req = urllib.request.Request(url, headers=self.HEADERS)

            with urllib.request.urlopen(req, timeout=15) as resp:
                html = resp.read().decode("utf-8", errors="ignore")

            results = []

            # Extrai links e títulos do Google
            # Padrão: <a href="/url?q=URL&..."><h3>TÍTULO</h3></a>
            blocks = re.findall(
                r'<a[^>]*href="/url\?q=([^&"]+)[^"]*"[^>]*>.*?<h3[^>]*>(.*?)</h3>',
                html, re.DOTALL
            )

            for link, title in blocks[:max_results]:
                clean_title = re.sub(r'<[^>]+>', '', title).strip()
                real_url = urllib.parse.unquote(link)

                if clean_title and real_url.startswith("http"):
                    results.append({
                        "title": clean_title,
                        "text": "",
                        "url": real_url
                    })

            return results

        except Exception:
            return []

    def _search_duckduckgo_api(self, query, max_results):
        """Último fallback — API Instant Answer (limitada mas confiável)."""
        try:
            encoded = urllib.parse.quote(query)
            url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_html=1"
            req = urllib.request.Request(url, headers={"User-Agent": "JARVIS/1.0"})

            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            results = []

            if data.get("AbstractText"):
                results.append({
                    "title": data.get("Heading", "Resultado"),
                    "text": data["AbstractText"],
                    "url": data.get("AbstractURL", "")
                })

            for topic in data.get("RelatedTopics", [])[:max_results]:
                if "Text" in topic:
                    results.append({
                        "title": topic.get("Text", "")[:80],
                        "text": topic.get("Text", ""),
                        "url": topic.get("FirstURL", "")
                    })

            return results

        except Exception:
            return []