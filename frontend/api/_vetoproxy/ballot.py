"""Tidies the list of proposals, so the same board election is not counted twice."""

import re

NUMBERS = {w: i for i, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen".split(), 1)}
GROUP = re.compile(r"(?i)\belect(?:ion)?\b.*\b(?:directors|nominees|board members)\b")


def _is_board(proposal):
    return str(proposal.get("type") or "").lower() in ("board", "board_election", "director", "director_election")


def _seats(text):
    found = re.search(r"\b(\d{1,2}|" + "|".join(NUMBERS) + r")\b(?=[\w\s,'’-]{0,40}\b(?:directors|nominees|nominated|individuals|members)\b)", text.lower())
    return (NUMBERS.get(found.group(1)) or int(found.group(1))) if found else None


def tidy(proposals):
    """A filing may name every nominee, or only the group. If every nominee is
    listed, drop the group entry. If only some are, keep the group and drop them."""
    groups = [p for p in proposals if _is_board(p) and GROUP.search(str(p.get("title") or ""))]
    people = [p for p in proposals if _is_board(p) and p not in groups]
    if not groups or not people:
        return proposals
    seats = _seats(f"{groups[0].get('title') or ''}. {groups[0].get('description') or ''}")
    drop = groups if seats and len(people) >= seats else people
    return [p for p in proposals if not any(p is d for d in drop)]
