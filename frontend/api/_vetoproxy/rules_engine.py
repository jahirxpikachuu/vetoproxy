"""
Deterministic rules engine. No AI in here.

Takes the proposals found in a filing and the investor's compiled rules, and
returns one decision per proposal: YES, NO or REVIEW.

The guiding principle: when the filing does not contain the fact a rule needs,
or two rules disagree, a person decides. The engine never guesses.
"""

import re

TYPE_ALIASES = {
    "executive_pay": "executive_pay", "compensation": "executive_pay", "say_on_pay": "executive_pay",
    "board": "board", "board_election": "board", "director": "board", "director_election": "board",
    "climate": "climate", "environment": "climate", "environmental": "climate",
    "esg": "esg", "diversity": "esg",
    "merger": "merger", "acquisition": "merger", "m&a": "merger",
    "auditor": "auditor", "auditor_ratification": "auditor",
    "general": "general", "all": "general",
}
YES_WORDS = {"yes", "support", "for", "approve"}
STOPWORDS = {
    "about", "above", "against", "always", "below", "board", "company", "never", "other", "proposal",
    "proposals", "related", "shareholder", "shareholders", "stockholder", "support", "their", "these",
    "those", "votes", "voting", "which", "would",
}

# How specific a match is. The most specific rule wins.
THRESHOLD, EXPLICIT, IMPLIED, GENERAL = 4, 3, 2, 1


def apply_rules(proposals, rules):
    usable = [r for r in rules or [] if isinstance(r, dict)]
    return [_decide(p, usable) for p in proposals or [] if isinstance(p, dict)]


def _text(value):
    return str(value).strip() if value is not None else ""


def _number(value):
    """Accepts 12, 12.5, "12%" and "12.5 percent". Anything else is unknown."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    found = re.search(r"-?\d+(?:\.\d+)?", str(value).replace(",", ""))
    return float(found.group()) if found else None


def _kind(value):
    return TYPE_ALIASES.get(_text(value).lower(), "other")


def _action(rule):
    return "YES" if _text(rule.get("action")).lower() in YES_WORDS else "NO"


def _opposite(vote):
    return "NO" if vote == "YES" else "YES"


def _rule_text(rule):
    return _text(rule.get("original")) or _text(rule.get("condition")) or "Unnamed rule"


def _limit(rule, amount, limit, unit):
    """Compare a number from the filing with the rule's limit."""
    below = _text(rule.get("operator")).lower() in ("below", "under", "less", "less_than")
    hit = amount < limit if below else amount > limit
    vote = _action(rule) if hit else _opposite(_action(rule))
    fact = f"The filing says {amount:g}{unit}; the limit is {limit:g}{unit}"
    return THRESHOLD, vote, "HIGH", fact


def _match(proposal, rule):
    """Returns (priority, vote, confidence, reason), or None if the rule does not apply.
    A vote of None means the rule applies but the filing lacks the fact it needs."""
    kind, rule_kind = _kind(proposal.get("type")), _kind(rule.get("type"))
    words = f"{_text(rule.get('original'))} {_text(rule.get('condition'))}".lower()
    limit = _number(rule.get("threshold"))

    if rule_kind == "general":
        return GENERAL, _action(rule), "MEDIUM", "Covered by a general rule"

    if rule_kind == "executive_pay" and kind == "executive_pay":
        if limit is None:
            return EXPLICIT, _action(rule), "HIGH", "Pay proposal"
        amount = _number(proposal.get("value"))
        if amount is None:
            return THRESHOLD, None, None, "The filing does not state the size of the pay change"
        return _limit(rule, amount, limit, "%")

    if rule_kind == "board" and kind == "board":
        if limit is not None:
            seats = _number(proposal.get("board_seats"))
            if seats is None:
                return THRESHOLD, None, None, "The filing does not state how many boards the nominee sits on"
            return _limit(rule, seats, limit, " boards")
        if "independent" in words or "insider" in words:
            wants = not re.search(r"non-?\s?independent|not independent|insider", words)
            independent = proposal.get("independent")
            if not isinstance(independent, bool):
                return EXPLICIT, None, None, "The filing does not state whether the nominee is independent"
            fact = "Nominee is independent" if independent else "Nominee is not independent"
            if independent == wants:
                return EXPLICIT, _action(rule), "HIGH", fact
            return IMPLIED, _opposite(_action(rule)), "MEDIUM", fact
        return EXPLICIT, _action(rule), "HIGH", "Board election"

    # An ESG rule covers climate proposals too, but not the other way round.
    if rule_kind == kind and kind in ("climate", "esg", "merger", "auditor"):
        return EXPLICIT, _action(rule), "HIGH", "Same kind of proposal"
    if rule_kind == "esg" and kind == "climate":
        return IMPLIED, _action(rule), "MEDIUM", "Climate counts as ESG"

    if rule_kind == "other":
        if re.search(r"\b(everything|anything|all (?:other )?(?:proposals|ballots|items|matters))\b", words):
            return GENERAL, _action(rule), "MEDIUM", "Covered by a general rule"
        topic = {w for w in re.findall(r"[a-z]{5,}", _text(rule.get("condition")).lower()) if w not in STOPWORDS}
        found = set(re.findall(r"[a-z]{5,}", f"{_text(proposal.get('title'))} {_text(proposal.get('description'))}".lower()))
        if topic and topic <= found:
            return IMPLIED, _action(rule), "MEDIUM", "The proposal mentions " + ", ".join(sorted(topic))
    return None


def _decide(proposal, rules):
    matches = [(m, r) for m, r in ((_match(proposal, r), r) for r in rules) if m]
    if not matches:
        return _result(proposal, "REVIEW", "No matching rule", "REQUIRES_HUMAN_REVIEW", "None of your rules cover this proposal")

    top = max(m[0] for m, _ in matches)
    best = [(m, r) for m, r in matches if m[0] == top]
    unknown = next(((m, r) for m, r in best if m[1] is None), None)
    if unknown:
        return _result(proposal, "REVIEW", _rule_text(unknown[1]), "REQUIRES_HUMAN_REVIEW", unknown[0][3])
    if len({m[1] for m, _ in best}) > 1:
        return _result(proposal, "REVIEW", " / ".join(_rule_text(r) for _, r in best), "REQUIRES_HUMAN_REVIEW", "Your rules disagree on this proposal")
    (_, vote, confidence, reason), rule = best[0]
    return _result(proposal, vote, _rule_text(rule), confidence, reason)


def _result(proposal, vote, rule, confidence, reason):
    return {
        "proposal": _text(proposal.get("title")) or "Untitled proposal",
        "type": _kind(proposal.get("type")),
        "vote": vote,
        "rule_triggered": rule,
        "confidence": confidence,
        "reason": reason,
        "description": _text(proposal.get("description")),
    }
