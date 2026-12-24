"""Turns a filing into plain text and keeps the parts that describe proposals."""

import html
import re

MAX_CHARS = 18_000   # fits the free AI tier's per-minute limit
OPENING = 5_000
WINDOW = 1_300


def to_text(raw):
    raw = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<!--.*?-->", " ", raw)
    # Only real tags: a pasted "fees < 5% and > 2%" must survive.
    raw = re.sub(r"</?[a-zA-Z][^<>]*>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def relevant(text):
    """Proxy filings run to hundreds of pages. Keep the opening, where the ballot
    is listed, plus the text around each numbered proposal."""
    if len(text) <= MAX_CHARS:
        return text
    parts, end, size = [text[:OPENING]], OPENING, OPENING
    for found in re.finditer(r"(?i)\b(?:proposal|item)\s+(?:no\.?\s*)?\d{1,2}\b", text):
        start = max(end, found.start() - 100)
        stop = min(len(text), found.start() + WINDOW)
        if stop <= start:
            continue
        if size + stop - start > MAX_CHARS:
            break
        parts.append(text[start:stop])
        size += stop - start
        end = stop
    if len(parts) == 1:
        return text[:MAX_CHARS]
    independence = re.search(r"(?i)determined that .{0,600}?\bindependent\b", text[end:])
    if independence:
        start = end + independence.start()
        parts.append(text[start:start + 900])
    return " ... ".join(parts)
