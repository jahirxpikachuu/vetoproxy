import copy
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))

from index import app  # noqa: E402
from _vetoproxy import ai, edgar, vetochain  # noqa: E402
from _vetoproxy.ballot import tidy  # noqa: E402
from _vetoproxy.filing_text import MAX_CHARS, relevant, to_text  # noqa: E402
from _vetoproxy.policy_parser import parse_policy  # noqa: E402
from _vetoproxy.rules_engine import apply_rules  # noqa: E402


def rule(type, action, threshold=None, operator=None, condition="", original=None):
    return dict(type=type, action=action, threshold=threshold, operator=operator, condition=condition, original=original or condition or type)


def item(type, title="Item", **facts):
    return dict(type=type, title=title, **facts)


def vote(proposal, *rules):
    return apply_rules([proposal], list(rules))[0]["vote"]


NO_ABOVE_10 = rule("executive_pay", "no", 10, "above", "executive pay raise above 10 percent")


@pytest.mark.parametrize("value,expected", [(15, "NO"), (10, "YES"), (8, "YES"), ("12%", "NO"), (None, "REVIEW"), ("unknown", "REVIEW")])
def test_pay_limit(value, expected):
    assert vote(item("executive_pay", value=value), NO_ABOVE_10) == expected


def test_limit_follows_the_requested_vote_and_direction():
    assert vote(item("executive_pay", value=8), rule("executive_pay", "yes", 5, "above")) == "YES"
    assert vote(item("executive_pay", value=3), rule("executive_pay", "yes", 5, "below")) == "YES"
    assert vote(item("executive_pay", value=9), rule("executive_pay", "yes", 5, "below")) == "NO"


def test_rules_do_not_leak_into_other_kinds_of_proposals():
    assert vote(item("auditor", "Ratify auditor", description="executive pay and fees above"), NO_ABOVE_10) == "REVIEW"
    assert vote(item("merger", "Merger", description="approved by the board of directors"), rule("board", "yes", condition="independent board members")) == "REVIEW"


def test_specific_rule_beats_general_rule_in_any_order():
    general, climate = rule("other", "no", condition="everything else"), rule("climate", "yes")
    assert vote(item("climate"), general, climate) == vote(item("climate"), climate, general) == "YES"
    assert vote(item("merger"), general, climate) == "NO"


def test_disagreeing_rules_go_to_a_person():
    assert vote(item("merger"), rule("merger", "yes"), rule("merger", "no")) == "REVIEW"


def test_board_rules():
    independent = rule("board", "yes", condition="independent directors")
    assert [vote(item("board_election", independent=i), independent) for i in (True, False, None)] == ["YES", "NO", "REVIEW"]
    insiders = rule("board", "no", condition="non-independent directors")
    assert [vote(item("board_election", independent=i), insiders) for i in (True, False)] == ["YES", "NO"]
    busy = rule("board", "no", 4, "above", "more than 4 boards")
    assert [vote(item("board_election", board_seats=n), busy) for n in (6, 2, None)] == ["NO", "YES", "REVIEW"]


def test_messy_ai_output_does_not_crash():
    assert vote(dict(type=None, title=None, description=None), NO_ABOVE_10) == "REVIEW"
    assert apply_rules([None, "x"], [None, NO_ABOVE_10]) == []


def test_built_in_policy_reader():
    rules, skipped = parse_policy("Vote against executive pay raises above 10%.\nVote against board members serving on more than 4 boards.\n- Support climate disclosure.\nBe nice.")
    assert [(r["type"], r["action"], r["threshold"], r["operator"]) for r in rules] == [
        ("executive_pay", "no", 10.0, "above"), ("board", "no", 4.0, "above"), ("climate", "yes", None, None)]
    assert skipped == ["Be nice."]


def test_chain_survives_a_browser_and_shows_edits():
    chain = vetochain.append(vetochain.new_chain(), [{"vote": "NO", "company": "Étterem"}, {"vote": "YES"}, {"vote": "NO"}])
    chain = json.loads(json.dumps(chain))
    assert vetochain.corrupted_blocks(chain) == []
    for i, change in [(0, "genesis"), (1, "vote"), (2, "hash"), (3, "previous_hash")]:
        edited = copy.deepcopy(chain)
        (edited[i]["data"] if change in ("genesis", "vote") else edited[i])["message" if change == "genesis" else change] = "edited"
        assert i in vetochain.corrupted_blocks(edited)
    assert vetochain.corrupted_blocks([chain[0], chain[2], chain[3]])


def test_filing_text():
    assert to_text("<style>x{}</style><p>Fees &amp; pay</p> 3 < 5 and 7 > 2") == "Fees & pay 3 < 5 and 7 > 2"
    long = "intro " * 2000 + "filler " * 40000 + "Proposal 3: Approve the merger with Acorn" + " filler" * 9000
    kept = relevant(long)
    assert "merger with Acorn" in kept and len(kept) < MAX_CHARS + 500


def test_edgar_picks_the_newest_proxy():
    recent = dict(form=["10-K", "DEF 14A", "DEF 14A"], accessionNumber=["1", "0-2", "0-3"], primaryDocument=["a", "new.htm", "old.htm"], filingDate=["2026", "2026", "2025"])
    assert edgar.latest_proxy({"filings": {"recent": recent}}) == ("02", "new.htm", "2026")
    assert edgar.latest_proxy({}) is None


@pytest.fixture
def client(monkeypatch):
    for name in ("GROQ_API_KEY", "SEC_USER_AGENT"):
        monkeypatch.delenv(name, raising=False)
    return app.test_client()


def test_whole_journey_without_any_keys(client):
    rules = client.post("/api/compile-policy", json={"raw_policy": "Vote against pay raises above 10%.\nVote against directors on more than 4 boards.\nSupport climate disclosure."}).get_json()
    assert rules["engine"] == "built-in"
    sample = client.get("/api/sample").get_json()
    first = client.post("/api/vote", json={**sample, "rules": rules["compiled_rules"]}).get_json()
    assert [d["vote"] for d in first["decisions"]] == ["NO", "YES", "YES", "NO", "YES", "REVIEW", "REVIEW"]
    again = client.post("/api/vote", json={**sample, "rules": rules["compiled_rules"], "chain": first["chain"]}).get_json()
    assert len(again["chain"]) == 15
    assert client.post("/api/verify-chain", json={"chain": again["chain"]}).get_json()["valid"]
    again["chain"][2]["data"]["vote"] = "NO"
    assert client.post("/api/verify-chain", json={"chain": again["chain"]}).get_json()["corrupted_blocks"] == [2]
    assert client.post("/api/vote", json={**sample, "rules": rules["compiled_rules"], "chain": again["chain"]}).status_code == 409


def test_clear_errors(client):
    assert client.post("/api/compile-policy", data="nonsense").status_code == 400
    assert client.get("/api/fetch-proxy?ticker=AAPL").status_code == 503
    assert client.get("/api/fetch-proxy?ticker=../x").status_code == 400
    assert client.post("/api/verify-chain", json={"chain": [None, 3]}).get_json()["valid"] is False


def test_ai_answer_is_read_safely(client, monkeypatch):
    class Reply:
        status_code, text = 200, ""

        def __init__(self, content):
            self.content = content

        def json(self):
            return {"choices": [{"message": {"content": self.content}}]}

    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: Reply('{"proposals": [{"title": "Pay", "type": "executive_pay"}, "junk"]}'))
    assert len(client.post("/api/extract-proposals", json={"filing_text": "x"}).get_json()["proposals"]) == 1
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: Reply("not json"))
    assert client.post("/api/extract-proposals", json={"filing_text": "x"}).status_code == 503


def test_board_election_is_counted_once():
    group = item("board_election", "Election of Directors", description="Elect eight nominated individuals to the Board.")
    people = [item("board_election", f"Person {i}") for i in range(8)]
    pay = item("executive_pay", "Pay")
    assert tidy([group, pay, *people]) == [pay, *people]
    assert tidy([group, pay, *people[:3]]) == [group, pay]
    assert tidy([item("board_election", "Election of 12 Directors"), *people]) == [item("board_election", "Election of 12 Directors")]
    assert tidy(people) == people and tidy([group, pay]) == [group, pay]


def test_backup_model_steps_in_at_the_limit(monkeypatch):
    used = []

    class Reply:
        text = ""

        def __init__(self, status):
            self.status_code = status

        def json(self):
            return {"choices": [{"message": {"content": '{"rules": [{"type": "merger"}]}'}}]}

    def post(url, json, **_):
        used.append(json["model"])
        return Reply(429 if len(used) == 1 else 200)

    monkeypatch.setenv("GROQ_API_KEY", "test")
    monkeypatch.setattr(ai.requests, "post", post)
    assert ai.ask("x", "y", "rules") == [{"type": "merger"}]
    assert used == [ai.DEFAULT_MODEL, ai.BACKUP_MODEL]


def test_example_rules_show_every_kind_of_decision(client):
    text = "Support independent directors.\nApprove the auditor.\nSupport climate disclosure.\nVote against executive pay raises above 10%."
    policy = client.post("/api/compile-policy", json={"raw_policy": text}).get_json()
    assert policy["skipped"] == []
    voted = client.post("/api/vote", json={**client.get("/api/sample").get_json(), "rules": policy["compiled_rules"]}).get_json()
    assert [d["vote"] for d in voted["decisions"]] == ["NO", "YES", "YES", "NO", "YES", "YES", "REVIEW"]


def test_long_filings_are_marked_as_partly_read(client, monkeypatch):
    monkeypatch.setattr(ai, "ask", lambda *_: [{"title": "Pay", "type": "executive_pay"}])
    short = client.post("/api/extract-proposals", json={"filing_text": "Proposal 1: Pay"}).get_json()
    long = client.post("/api/extract-proposals", json={"filing_text": "Proposal 1: Pay " + "word " * 9000}).get_json()
    assert (short["partial"], long["partial"]) == (False, True)
