"""
A small built-in reader for plain-English rules, used when the AI is not
available. It understands direct sentences such as "Vote against pay raises
above 10%" and reports what it could not read.
"""

import re

KINDS = [
    ("executive_pay", r"\bpay\b|compensation|salar|bonus|incentive"),
    ("auditor", r"auditor|accounting firm"),
    ("merger", r"merger|acquisition|buyout|takeover"),
    ("climate", r"climate|emission|carbon|environment"),
    ("esg", r"\besg\b|sustainab|diversity|human rights"),
    ("board", r"\bboards?\b|director|nominee"),
]
NO = r"\bagainst\b|\bno\b|\breject\b|\boppose\b|\bnever\b|\bblock\b|\bdo not (?:support|approve)\b"
YES = r"\bfor\b|\byes\b|\bsupport\b|\bapprove\b|\bin favou?r\b|\bback\b"
BELOW = r"\b(?:below|under|less than|fewer than)\b"
ABOVE = r"\b(?:above|over|more than|greater than|exceed(?:s|ing)?)\b"


def parse_policy(text):
    rules, skipped = [], []
    for sentence in re.split(r"\n+|(?<=[.;!])\s+", text):
        sentence = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", sentence).strip()
        if not sentence:
            continue
        low = sentence.lower()
        action = "no" if re.search(NO, low) else "yes" if re.search(YES, low) else None
        kind = next((k for k, pattern in KINDS if re.search(pattern, low)), None)
        if kind is None and re.search(r"\b(?:everything|anything|all (?:other )?(?:proposals|items|matters))\b", low):
            kind = "general"
        if action is None or kind is None:
            skipped.append(sentence)
            continue
        limit = re.search(rf"(?:{ABOVE}|{BELOW})\s+(\d+(?:\.\d+)?)", low)
        rules.append({
            "original": sentence, "type": kind, "condition": sentence.rstrip("."), "action": action,
            "threshold": float(limit.group(1)) if limit else None,
            "operator": ("below" if re.search(BELOW, low) else "above") if limit else None,
        })
    return rules, skipped
