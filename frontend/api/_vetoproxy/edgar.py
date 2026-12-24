"""Finds a company's latest DEF 14A proxy statement on SEC EDGAR."""

import os

import requests

TIMEOUT = 20


class FilingNotFoundError(Exception):
    pass


class EdgarUnavailableError(Exception):
    pass


def _get(url):
    # The SEC blocks automated requests that do not name a contact email.
    contact = os.environ.get("SEC_USER_AGENT", "").strip()
    if not contact:
        raise EdgarUnavailableError("Ticker search is not set up on this server.")
    try:
        response = requests.get(url, headers={"User-Agent": contact}, timeout=TIMEOUT)
    except requests.RequestException as error:
        raise EdgarUnavailableError("The SEC website did not answer. Try again in a minute.") from error
    if response.status_code == 404:
        raise FilingNotFoundError("That filing is no longer on SEC EDGAR.")
    if response.status_code != 200:
        raise EdgarUnavailableError("The SEC website refused the request. Try again in a minute.")
    return response


def latest_proxy(submissions):
    """Pick the newest DEF 14A from an EDGAR submissions record."""
    recent = submissions.get("filings", {}).get("recent", {})
    for form, accession, document, date in zip(
        recent.get("form", []), recent.get("accessionNumber", []), recent.get("primaryDocument", []), recent.get("filingDate", [])
    ):
        if form == "DEF 14A" and document:
            return accession.replace("-", ""), document, date
    return None


def fetch_proxy_filing(ticker):
    companies = _get("https://www.sec.gov/files/company_tickers.json").json().values()
    wanted = ticker.upper().replace(".", "-")
    company = next((c for c in companies if c["ticker"].upper() == wanted), None)
    if not company:
        raise FilingNotFoundError(f"{ticker} is not a ticker the SEC knows.")
    cik = int(company["cik_str"])
    found = latest_proxy(_get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json())
    if not found:
        raise FilingNotFoundError(f"{ticker} has no recent DEF 14A filing. Foreign companies often file other forms.")
    accession, document, date = found
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}"
    return {"html": _get(url).text, "company": company["title"], "url": url, "filed": date}
