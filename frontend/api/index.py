"""VetoProxy API. Runs as one Vercel function; locally: python api/index.py"""

import io
import os
import sys

from flask import Flask, jsonify, request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _vetoproxy import ai, vetochain  # noqa: E402
from _vetoproxy.ballot import tidy  # noqa: E402
from _vetoproxy.edgar import EdgarUnavailableError, FilingNotFoundError, fetch_proxy_filing  # noqa: E402
from _vetoproxy.filing_text import relevant, to_text  # noqa: E402
from _vetoproxy.policy_parser import parse_policy  # noqa: E402
from _vetoproxy.rules_engine import apply_rules  # noqa: E402
from _vetoproxy.sample import SAMPLE  # noqa: E402

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # Vercel accepts at most 4.5 MB
MAX_POLICY, MAX_ITEMS, MAX_BLOCKS = 4_000, 60, 2_000


def fail(message, status):
    return jsonify({"error": message}), status


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@app.errorhandler(413)
def too_large(_):
    return fail("That file is over 4 MB. Paste the text instead.", 413)


@app.errorhandler(500)
def broken(_):
    return fail("Something went wrong on our side. Try again.", 500)


@app.errorhandler(ai.AIUnavailableError)
@app.errorhandler(EdgarUnavailableError)
def unavailable(error):
    return fail(str(error), 503)


@app.errorhandler(FilingNotFoundError)
def not_found(error):
    return fail(str(error), 404)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "ai": ai.configured(), "ticker_search": ai.configured() and bool(os.environ.get("SEC_USER_AGENT", "").strip())})


@app.post("/api/compile-policy")
def compile_policy():
    text = str(body().get("raw_policy") or "").strip()
    if not text:
        return fail("Write at least one rule first.", 400)
    if len(text) > MAX_POLICY:
        return fail(f"Keep your policy under {MAX_POLICY:,} characters.", 400)
    rules, skipped, engine = [], [], "ai"
    try:
        rules = ai.ask(ai.POLICY, text, "rules")
    except ai.AIUnavailableError:
        pass
    if not rules:
        engine = "built-in"
        rules, skipped = parse_policy(text)
    if not rules:
        return fail('No rule found. Try a sentence like "Vote against pay raises above 10%".', 422)
    return jsonify({"compiled_rules": rules[:MAX_ITEMS], "skipped": skipped, "engine": engine, "raw_input": text})


def read_proposals(text):
    """Returns the proposals, and whether the filing was too long to read in full."""
    excerpt = relevant(text)
    return tidy(ai.ask(ai.PROPOSALS, excerpt, "proposals"))[:MAX_ITEMS], len(excerpt) < len(text)


@app.get("/api/sample")
def sample():
    return jsonify(SAMPLE)


@app.get("/api/fetch-proxy")
def fetch_proxy():
    ticker = str(request.args.get("ticker") or "").strip().upper()
    if not ticker or len(ticker) > 10 or not ticker.replace(".", "").replace("-", "").isalnum():
        return fail("Enter a ticker such as AAPL.", 400)
    if not ai.configured():
        raise ai.AIUnavailableError("The AI reader is not set up on this server. Try the sample filing.")
    filing = fetch_proxy_filing(ticker)
    proposals, partial = read_proposals(to_text(filing["html"]))
    if not proposals:
        return fail("No proposals found in that filing.", 422)
    reply = jsonify({"proposals": proposals, "company": filing["company"], "source": "SEC EDGAR", "url": filing["url"], "filed": filing["filed"], "partial": partial})
    # Vercel keeps the answer for a day, so popular companies do not use up the free AI limit.
    reply.headers["Cache-Control"] = "public, max-age=0, s-maxage=86400"
    return reply


@app.post("/api/extract-proposals")
def extract_proposals():
    if request.files.get("file"):
        from pypdf import PdfReader
        upload = request.files["file"]
        try:
            pages = PdfReader(io.BytesIO(upload.read())).pages[:80]
            text = " ".join(page.extract_text() or "" for page in pages)
        except Exception:  # pypdf raises many kinds of errors on damaged files
            return fail("That PDF could not be read. Paste the text instead.", 422)
        company, source = os.path.splitext(os.path.basename(upload.filename or "Uploaded PDF"))[0][:80], "PDF"
        if not text.strip():
            return fail("That PDF holds pictures of text, not text. Paste the text instead.", 422)
    else:
        text, company, source = str(body().get("filing_text") or ""), "Pasted filing", "Pasted text"
        if not text.strip():
            return fail("Paste some filing text first.", 400)
    proposals, partial = read_proposals(to_text(text))
    if not proposals:
        return fail("No proposals found in that text.", 422)
    return jsonify({"proposals": proposals, "company": company, "source": source, "partial": partial})


@app.post("/api/vote")
def vote():
    data = body()
    proposals, rules, chain = data.get("proposals"), data.get("rules"), data.get("chain") or []
    if not isinstance(proposals, list) or not proposals:
        return fail("There are no proposals to vote on.", 400)
    if not isinstance(rules, list) or not rules:
        return fail("Compile a policy first.", 400)
    if not isinstance(chain, list) or len(chain) > MAX_BLOCKS:
        return fail("The audit ledger is not readable. Clear it and try again.", 400)
    if chain and vetochain.corrupted_blocks(chain):
        return fail("The audit ledger was changed, so new votes cannot be added. Check it on the Audit page.", 409)
    decisions = apply_rules(proposals[:MAX_ITEMS], rules[:MAX_ITEMS])
    company = str(data.get("company") or "Unknown company")[:120]
    chain = vetochain.append(chain or vetochain.new_chain(), [
        {"company": company, **{k: d[k] for k in ("proposal", "vote", "rule_triggered", "confidence", "reason")}} for d in decisions
    ])
    return jsonify({"decisions": decisions, "chain": chain})


@app.post("/api/verify-chain")
def verify_chain():
    chain = body().get("chain")
    if not isinstance(chain, list) or len(chain) > MAX_BLOCKS:
        return fail("The audit ledger is not readable.", 400)
    bad = vetochain.corrupted_blocks(chain)
    return jsonify({"valid": not bad, "total_blocks": len(chain), "corrupted_blocks": bad})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5001)))
