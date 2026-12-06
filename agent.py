"""DealHound agent: query -> encode -> retrieve -> score -> extract."""
import json

from sie_client import encode, extract, score


def load_deals(path="data/deals_sample.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def search(query, deals=None, top_k=3):
    deals = deals or load_deals()
    texts = [f"{d['title']} {d['summary']}" for d in deals]
    encode([query] + texts)  # embeddings for query + deals
    ranked = score(query, texts)  # SIE rerank
    order = ranked if isinstance(ranked, list) else list(range(len(deals)))
    out = []
    for i in order[:top_k]:
        d = dict(deals[i])
        d["entities"] = extract(texts[i])  # provider / amount / expiry
        out.append(d)
    return out


if __name__ == "__main__":
    import sys

    for d in search(" ".join(sys.argv[1:]) or "free Gemini credits"):
        print(f"- {d['title']} | {d.get('entities')}")
