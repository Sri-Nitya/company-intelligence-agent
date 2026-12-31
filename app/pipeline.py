from app.sheets import read_companies
from app.signals import collect_signals
from app.db import save_company, initialize_database
from app.judge import judge_company, calculate_fit
from app.db import save_verdict

def run_pipeline():
    initialize_database()
    companies = read_companies()
    for company in companies:
        name = company.get('Company Name')
        website = company.get('Website')
        if name and website:
            signals = collect_signals(name, website)
            save_company(name, website, signals)
            verdict = judge_company(name, signals)
            result = calculate_fit(verdict)
            save_verdict(website, result)

            print(f"Fit: {result['fit']}")
            print(f"Score: {result['score']}")
            print(f"Confidence: {result['confidence']}")
