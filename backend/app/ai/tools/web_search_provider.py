import requests

from app.core.config import settings


class WebSearchProvider:
    """
    Tavily web search provider.
    """

    SEARCH_URL = "https://api.tavily.com/search"

    @classmethod
    def search(
        cls,
        *,
        query: str,
        max_results: int = 5,
    ) -> list[dict]:
        """
        Search the web using Tavily.
        """

        response = requests.post(
            cls.SEARCH_URL,
            json={
                "api_key": settings.TAVILY_API_KEY,
                "query": query,
                "max_results": max_results,
            },
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        return data.get(
            "results",
            [],
        )