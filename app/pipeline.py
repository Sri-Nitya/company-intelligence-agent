from app.sheets import read_companies, write_verdict
from app.signals import collect_signals
from app.db import initialize_database, save_evaluation
from app.judge import judge_company, calculate_fit


def run_pipeline():
    initialize_database()
    companies = read_companies()
    outcomes = []
    for row_number, company in companies:
        name = company.get("Company Name", "").strip()
        website = company.get("Website", "").strip()
        if not name or not website:
            continue
        stage = "collection"
        try:
            signals = collect_signals(name, website)
            stage = "judgment"
            verdict = judge_company(name, signals)
            result = calculate_fit(verdict, signals)
            stage = "database"
            save_evaluation(name, website, signals, result)
            stage = "sheet_sync"
            write_verdict(row_number, result, signals)
            outcomes.append({"row": row_number, "company": name, "status": "complete"})
        except Exception as exc:
            outcomes.append({"row": row_number, "company": name, "status": "failed",
                             "stage": stage, "error": type(exc).__name__})
            print(f"{name}: {type(exc).__name__}: {exc}")
    return outcomes
