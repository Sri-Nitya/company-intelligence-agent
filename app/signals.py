from app.browser import collect_website_text
from app.wiki_browser import collect_wikipedia

def collect_signals(company_name: str, website: str) -> list[dict]:
    signals = []

    website_text = collect_website_text(website)
    if website_text:
        signals.append({
            "id": "S1",
            "source": website,
            "kind": "company_website",
            "text": website_text
        })

    wiki = collect_wikipedia(company_name)
    if wiki:
        signals.append({
            "id": "S2",
            "source": wiki["source"],
            "kind": "wikipedia",
            "text": wiki["text"]
        })
    return signals
