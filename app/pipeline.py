from app.sheets import read_companies
from app.signals import collect_signals
from app.db import save_company, initialize_database

def run_pipeline():
    initialize_database()
    companies = read_companies()
    for company in companies:
        name = company.get('Company Name')
        website = company.get('Website')
        if name and website:
            signals = collect_signals(name, website)
            save_company(name, website, signals)

            print(f"Saved {name}: {len(signals)} signals")
