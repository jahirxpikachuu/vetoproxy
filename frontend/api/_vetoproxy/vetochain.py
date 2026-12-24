"""
VetoChain: the audit ledger, built for BME HackNight 2026.

Every decision becomes a block that contains the SHA-256 hash of the block
before it, so changing an old decision breaks every block after it.

The server keeps no copy. The browser holds the chain and sends it along, which
keeps visitors' ledgers separate. It makes edits evident; it does not stop
someone from rebuilding a whole chain from scratch.
"""

import hashlib
import json
import time

GENESIS = {"type": "genesis", "message": "VetoProxy Audit Chain Initialized"}


def block_hash(block):
    content = json.dumps(
        {k: block.get(k) for k in ("index", "timestamp", "data", "previous_hash")},
        sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    )
    return hashlib.sha256(content.encode()).hexdigest()


def _make(index, data, previous_hash):
    # Whole milliseconds: a float can change its last digit on the way through a browser.
    block = {"index": index, "timestamp": int(time.time() * 1000), "data": data, "previous_hash": previous_hash}
    block["hash"] = block_hash(block)
    return block


def new_chain():
    return [_make(0, dict(GENESIS), "0")]


def append(chain, records):
    chain = list(chain)
    for record in records:
        chain.append(_make(len(chain), record, chain[-1]["hash"]))
    return chain


def corrupted_blocks(chain):
    """Indexes of blocks whose content, position or link no longer fits."""
    bad = []
    for i, block in enumerate(chain):
        if not isinstance(block, dict):
            bad.append(i)
            continue
        linked = block.get("previous_hash") == ("0" if i == 0 else (chain[i - 1] or {}).get("hash") if isinstance(chain[i - 1], dict) else None)
        genuine_start = i > 0 or block.get("data") == GENESIS
        if block.get("index") != i or block.get("hash") != block_hash(block) or not linked or not genuine_start:
            bad.append(i)
    return bad
