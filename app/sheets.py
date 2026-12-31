import os
import json
import gspread


def get_sheet():
    credentials_file = os.environ["GOOGLE_CREDENTIALS_FILE"]
    sheet_id = os.environ["SHEET_ID"]

    client = gspread.service_account(filename=credentials_file)

    return client.open_by_key(sheet_id).sheet1


def read_companies():
    sheet = get_sheet()
    rows = sheet.get_all_values()

    if not rows:
        return []

    headers = rows[0]
    companies = []

    for row_number, row in enumerate(rows[1:], start=2):
        company = dict(zip(headers, row))

        if company.get("Company Name") and company.get("Website"):
            companies.append((row_number, company))

    return companies


def write_verdict(row_number: int, result: dict, signals: list[dict]):
    sheet = get_sheet()

    sources = {
        signal["id"]: signal["source"]
        for signal in signals
    }

    evidence = [
        {
            "claim": item["claim"],
            "source": sources[item["signal_id"]],
            "criterion": item["criterion"],
            "quote": item["quote"]
        }
        for item in result["evidence"]
        if item["signal_id"] in sources
    ]

    values = [
        result["fit"],
        result["score"] if result["score"] is not None else "",
        result["confidence"],
        result["reasoning"],
        json.dumps(evidence, ensure_ascii=False),
        result["follow_up_question"]
    ]

    sheet.update(
        range_name=f"C{row_number}:H{row_number}",
        values=[values],
        value_input_option="RAW"
    )

