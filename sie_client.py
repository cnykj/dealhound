"""Minimal client for Superlinked Inference Engine (serverless REST).

Real calls need SIE_API_KEY + model IDs from the SIE console.
Without a key, methods fall back to a deterministic mock so the
pipeline can be exercised end to end.
"""
import os

import requests

BASE = os.environ.get("SIE_API_BASE", "https://api.superlinked.com/v1")
KEY = os.environ.get("SIE_API_KEY", "")
EMBED_MODEL = os.environ.get("SIE_EMBED_MODEL", "")
RERANK_MODEL = os.environ.get("SIE_RERANK_MODEL", "")
EXTRACT_MODEL = os.environ.get("SIE_EXTRACT_MODEL", "")


def _post(path, payload):
    r = requests.post(f"{BASE}{path}", json=payload,
                      headers={"Authorization": f"Bearer {KEY}"}, timeout=30)
    r.raise_for_status()
    return r.json()


def encode(texts):
    """Embed texts -> vectors. Used for the query and every deal."""
    if not KEY:
        return [[float(hash(t) % 100) / 100.0] * 8 for t in texts]
    return _post("/encode", {"model": EMBED_MODEL, "texts": texts})


def score(query, candidates):
    """Rerank candidate deals against the query. Returns scores."""
    if not KEY:
        return sorted(range(len(candidates)),
                      key=lambda i: -len(set(query) & set(candidates[i])))
    return _post("/score", {"model": RERANK_MODEL,
                            "query": query, "candidates": candidates})


def extract(text):
    """Pull structured entities: provider, credit amount, expiry."""
    if not KEY:
        return {"provider": None, "amount": None, "expiry": None,
                "mock": True}
    return _post("/extract", {"model": EXTRACT_MODEL, "text": text})
