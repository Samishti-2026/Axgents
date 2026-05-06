"""
Web search tool — lets the agent search the web using DuckDuckGo (no API key needed).
"""

from langchain.tools import tool


def _get_ddgs():
    """Import DDGS from whichever package name is installed."""
    try:
        from ddgs import DDGS
        return DDGS
    except ImportError:
        from duckduckgo_search import DDGS
        return DDGS


@tool
def web_search(query: str) -> str:
    """
    Search the web for current information using DuckDuckGo.
    Use this when you need up-to-date facts, news, or information you don't know.
    Input should be a search query string.
    """
    try:
        DDGS = _get_ddgs()
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        if not results:
            return f"No web results found for '{query}'. Try rephrasing the query or provide a general answer based on your knowledge."

        formatted = []
        for i, r in enumerate(results, 1):
            title = r.get('title', 'No title')
            body = r.get('body', r.get('description', ''))
            url = r.get('href', r.get('link', ''))
            
            formatted.append(
                f"[{i}] {title}\n"
                f"    {body}\n"
                f"    Source: {url}"
            )

        return "\n\n".join(formatted)

    except Exception as e:
        # Return error details for debugging
        error_msg = str(e)
        return (
            f"Web search encountered an error: {error_msg}\n"
            f"Please provide an answer based on your general knowledge about '{query}'."
        )
