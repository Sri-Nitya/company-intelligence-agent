import httpx

def collect_wikipedia(company_name: str) -> dict | None:
    url = "https://en.wikipedia.org/w/api.php"

    params = {
        "action": "query",
        "prop": "extracts|pageprops",
        "ppprop": "disambiguation",
        "redirects": 1,
        "titles": company_name,
        "exintro": 1,
        "explaintext": 1,
        "format": "json",
        "formatversion": 2
    }

    try:
        response = httpx.get(
            url,
            params=params,
            headers={"User-Agent": "CompanyIntelligenceAgent/1.0 (srinitya.narigiri03@gmail.com)"},
            timeout=15
        )
        response.raise_for_status()

        pages = response.json()["query"]["pages"]
        page = pages[0]

        if (page.get("missing") or not page.get("extract")
                or "disambiguation" in page.get("pageprops", {})):
            return None
        if page.get("title", "").casefold() != company_name.strip().casefold():
            return None

        return {
            "source": f"https://en.wikipedia.org/?curid={page['pageid']}",
            "text": page["extract"]
        }

    except (httpx.HTTPError, KeyError, IndexError) as error:
        print(f"Wikipedia collection failed: {error}")
        return None
