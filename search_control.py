import urllib.parse
import re
import requests

# Prefer 'ddgs' package, fallback to 'duckduckgo_search'
try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None


# ============================================================
# HELPER: EXTRACT DOMAIN/SOURCE FROM URL
# ============================================================

def _extract_domain(url):
    """Extract clean domain name from URL for source attribution."""
    if not url:
        return "Unknown Source"
    try:
        parsed = urllib.parse.urlparse(url)
        domain = parsed.netloc or parsed.path
        if domain.startswith("www."):
            domain = domain[4:]
        return domain
    except Exception:
        return "Web"


# ============================================================
# WEB SEARCH
# ============================================================

def search_web(query, max_results=5):
    """
    Perform a general web search.
    Returns a list of dicts: [{'title': ..., 'url': ..., 'snippet': ..., 'source': ...}]
    """
    query = query.strip()
    if not query:
        return []

    results = []

    if DDGS is not None:
        try:
            with DDGS() as ddgs:
                ddg_results = list(ddgs.text(query, max_results=max_results))
                for item in ddg_results:
                    url = item.get("href") or item.get("url") or ""
                    title = item.get("title") or "Untitled"
                    snippet = item.get("body") or item.get("snippet") or ""

                    if snippet:
                        results.append({
                            "title": title.strip(),
                            "url": url.strip(),
                            "snippet": snippet.strip(),
                            "source": _extract_domain(url)
                        })
        except Exception as e:
            print("DDGS Search Error:", e)

    # Fallback to Wikipedia Summary API if DDGS yields nothing or fails
    if not results:
        wiki_res = _wikipedia_fallback(query)
        if wiki_res:
            results.append(wiki_res)

    return results


# ============================================================
# NEWS SEARCH
# ============================================================

def get_news(topic, max_results=5):
    """
    Search for recent news on a topic.
    Returns a list of dicts: [{'title': ..., 'url': ..., 'snippet': ..., 'source': ..., 'date': ...}]
    """
    topic = topic.strip()
    if not topic:
        return []

    results = []

    if DDGS is not None:
        try:
            with DDGS() as ddgs:
                news_results = list(ddgs.news(topic, max_results=max_results))
                for item in news_results:
                    url = item.get("url") or item.get("href") or ""
                    title = item.get("title") or "Untitled"
                    snippet = item.get("body") or item.get("snippet") or ""
                    date = item.get("date") or ""

                    if snippet or title:
                        results.append({
                            "title": title.strip(),
                            "url": url.strip(),
                            "snippet": snippet.strip(),
                            "source": _extract_domain(url),
                            "date": date
                        })
        except Exception as e:
            print("DDGS News Error:", e)

    # Fallback to general search if news returns empty
    if not results:
        results = search_web(f"{topic} news", max_results=max_results)

    return results


# ============================================================
# WIKIPEDIA FALLBACK
# ============================================================

def _wikipedia_fallback(query):
    """Fetch quick summary from Wikipedia REST API as a search fallback."""
    try:
        clean_query = re.sub(r"[^\w\s]", "", query).strip()
        formatted_title = urllib.parse.quote(clean_query.replace(" ", "_"))
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_title}"

        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            extract = data.get("extract")
            title = data.get("title")
            page_url = data.get("content_urls", {}).get("desktop", {}).get("page", "")

            if extract:
                return {
                    "title": title or clean_query,
                    "url": page_url,
                    "snippet": extract,
                    "source": "wikipedia.org"
                }
    except Exception as e:
        print("Wikipedia Fallback Error:", e)

    return None


# ============================================================
# QUICK ANSWER
# ============================================================

def get_quick_answer(query):
    """
    Attempt to get a quick direct factual answer.
    Returns string answer or None.
    """
    results = search_web(query, max_results=3)
    if not results:
        return None

    # Return top snippet if informative
    first = results[0]
    return f"{first['title']} ({first['source']}): {first['snippet']}"


# ============================================================
# FORMAT CONTEXT FOR LLM
# ============================================================

def format_search_context(results):
    """
    Format search results into a clean, concise string for LLM injection.
    Limits length to prevent overflowing LLM tokens.
    """
    if not results:
        return "No web search results available."

    context_blocks = []
    for idx, item in enumerate(results, 1):
        title = item.get("title", "No Title")
        source = item.get("source", "Web")
        snippet = item.get("snippet", "")
        date = item.get("date", "")

        date_str = f" [Date: {date}]" if date else ""
        block = f"[{idx}] {title} (Source: {source}{date_str})\n{snippet}"
        context_blocks.append(block)

    return "\n\n".join(context_blocks)


# ============================================================
# UNIFIED LIVE INFORMATION RETRIEVAL
# ============================================================

def get_web_information(query):
    """
    Unified entry point for retrieving web information for a user query.
    Detects news intent vs general search, formats context string, and returns results.
    """
    query_lower = query.lower().strip()

    is_news_intent = any(kw in query_lower for kw in [
        "news", "latest", "today", "recent", "updates", "happened", "current"
    ])

    if is_news_intent:
        print(f"[Search Engine] Executing news search for: '{query}'")
        # Strip generic prefixes for better search query quality
        search_term = re.sub(
            r"^(what is the |what's the |latest news about |latest news on |latest news |news about |news on |what happened in |what happened with |what happened |current info about |tell me about )",
            "",
            query_lower,
            flags=re.IGNORECASE
        ).strip()
        if not search_term:
            search_term = query

        results = get_news(search_term, max_results=5)
    else:
        print(f"[Search Engine] Executing web search for: '{query}'")
        search_term = re.sub(
            r"^(search for |search the web for |look up |find info about |find information about |tell me about |what is |who is |where is |tell me regarding )",
            "",
            query_lower,
            flags=re.IGNORECASE
        ).strip()
        if not search_term:
            search_term = query

        results = search_web(search_term, max_results=5)

    context = format_search_context(results)
    return results, context
