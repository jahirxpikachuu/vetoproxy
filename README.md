<p align="center">
  <img src="frontend/public/logo192.png" width="96" alt="" />
</p>

<h1 align="center">VetoProxy</h1>

<p align="center">
  Write how you want to vote, in plain English. VetoProxy applies it to every item on a company's ballot and explains each decision.
</p>

<p align="center">
  <a href="https://vetoproxy-weld.vercel.app"><b>Try the demo</b></a>. It has a sample ballot, so you need no account and no file.
</p>

## What it does

Shareholders vote on things like executive pay, board members and mergers. Big investors face thousands of these votes a year.

1. **Write your rules**, such as "Vote against pay raises above 10%".
2. **Choose a ballot**: the sample, a US company's ticker, a PDF, or pasted text.
3. **Read the decisions**: for, against, or "a person should look at this", each with the reason.
4. **Check the ledger**: every decision is chained to the one before it, so a later edit shows.

## AI reads, it never votes

AI turns text into data in two places: your rules, and the proposals in a filing. The votes come from plain Python in [`rules_engine.py`](frontend/api/_vetoproxy/rules_engine.py), so every decision can be traced to a rule and a fact.

If the filing does not state a fact a rule needs, or two rules disagree, the item is flagged for a person. The engine does not guess.

## Limits

- It suggests votes. It does not send them to anyone.
- AI can misread a filing. Check the filing before you rely on a result.
- The ledger lives in your browser. It shows edits, but it is not a public blockchain, and someone could rebuild a whole ledger from scratch.
- Ticker search covers companies that file a DEF 14A with the US SEC.

## Run it yourself

You need Python 3.10 or newer and Node.js 18 or newer.

```bash
cd frontend
pip install -r requirements.txt
npm install
python api/index.py     # the API, in one terminal
npm run dev             # the app, in another
```

Open `http://localhost:5173`. The sample ballot works without any keys.

| Variable | Needed for |
|---|---|
| `GROQ_API_KEY` | AI reading of rules, PDFs, pasted text and SEC filings |
| `SEC_USER_AGENT` | Ticker search. The SEC asks for a name and contact email, such as `Your Name you@example.com` |
| `GROQ_MODEL` | Optional. The default is `openai/gpt-oss-120b` |

Tests: `pip install pytest && python -m pytest tests`

## How it is built

React and Vite for the app, and one Python (Flask) function for the API, both on Vercel. Filings come from SEC EDGAR.

## Team

Built at **BME HackNight 2026** by **el quattro**:

- Rehman Elahi
- Ahmed Mugeeb Yahya
- Ahmed Jahir
- Tinoda Sam Dangwa
