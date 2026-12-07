"""Minimal client for Superlinked Inference Engine (serverless REST).

Real calls need SIE_API_KEY + model IDs in .env (see .env.example).
Wire format follows https://superlinked.com/docs/reference/api
(verified live against https://api.superlinked.com, 2026-12-07):
  POST {BASE}/v1/encode/{model}   {"items": [{"id", "text"}]}
  POST {BASE}/v1/score/{model}    {"query": {"text"}, "items": [...]}
  POST {BASE}/v1/extract/{model}  {"items": [{"text"}], "params": {"labels": [...]}}
Responses must be requested as JSON (Accept: application/json);
the default is msgpack. The model goes in the URL path, not the body.

Without a key, methods fall back to a deterministic mock so the
pipeline can be exercised end to end.
"""
import os

import requests


def _load_dotenv():
    """Load .env next to this file (stdlib only, no dotenv dependency)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    except FileNotFoundError:
        pass


_load_dotenv()

BASE = os.environ.get("SIE_API_BASE", "https://api.superlinked.com").rstrip("/")
KEY = os.environ.get("SIE_API_KEY", "")
EMBED_MODEL = os.environ.get("SIE_EMBED_MODEL", "")
RERANK_MODEL = os.environ.get("SIE_RERANK_MODEL", "")
EXTRACT_MODEL = os.environ.get("SIE_EXTRACT_MODEL", "")

_HEADERS = {"Accept": "application/json", "Content-Type": "application/json"}


def _post(path, payload):
    headers = dict(_HEADERS)
    if KEY:
        headers["Authorization"] = f"Bearer {KEY}"
    r = requests.post(f"{BASE}{path}", json=payload, headers=headers,
                      timeout=120)
    r.raise_for_status()
    return r.json()


def encode(texts):
    """Embed texts -> dense vectors. Used for the query and every deal."""
    if not KEY:
        return [[float(hash(t) % 100) / 100.0] * 8 for t in texts]
    resp = _post(f"/v1/encode/{EMBED_MODEL}",
                 {"items": [{"id": f"item-{i}", "text": t}
                            for i, t in enumerate(texts)]})
    return [it["dense"]["values"] for it in resp["items"]]


def score(query, candidates):
    """Rerank candidate deals against the query. Returns indices best-first."""
    if not KEY:
        return sorted(range(len(candidates)),
                      key=lambda i: -len(set(query) & set(candidates[i])))
    resp = _post(f"/v1/score/{RERANK_MODEL}",
                 {"query": {"text": query},
                  "items": [{"id": str(i), "text": c}
                            for i, c in enumerate(candidates)]})
    return [int(s["item_id"])
            for s in sorted(resp["scores"], key=lambda s: -s["score"])]


_EXTRACT_LABELS = ["organization", "provider", "money",
                   "credit amount", "date", "expiry date"]


def extract(text):
    """Pull structured entities: provider, credit amount, expiry."""
    if not KEY:
        return {"provider": None, "amount": None, "expiry": None,
                "mock": True}
    resp = _post(f"/v1/extract/{EXTRACT_MODEL}",
                 {"items": [{"text": text}],
                  "params": {"labels": _EXTRACT_LABELS}})
    items = resp.get("items") or []
    entities = items[0].get("entities", []) if items else []

    def first(*labels):
        for e in entities:
            if e.get("label") in labels:
                return e.get("text")
        return None

    return {
        "provider": first("organization", "provider"),
        "amount": first("money", "credit amount"),
        "expiry": first("date", "expiry date"),
        "entities": entities,
    }
