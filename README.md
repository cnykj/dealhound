# DealHound — SIE-powered deal-search agent

Team: **DealHound** · Track 2: Agentic Engineering · Infer-a-thon with Superlinked

Ask in plain language, get ranked AI deals back. Not keyword matching:
a query is embedded, deals are reranked, and entities (provider, credit
amount, expiry) are extracted — all through Superlinked Inference Engine.

## How SIE is used

| Step | SIE call | Where |
|---|---|---|
| Embed query + deal text | `encode` | `sie_client.py: encode()` |
| Rerank candidates | `score` | `sie_client.py: score()` |
| Extract provider / amount / expiry | `extract` | `sie_client.py: extract()` |
| Orchestrate the three calls | — | `agent.py: search()` |

SIE model IDs are set in `.env` (`SIE_EMBED_MODEL`, `SIE_RERANK_MODEL`,
`SIE_EXTRACT_MODEL`) — pick them in the SIE console after claiming the
$20 free credit. No model IDs are hardcoded.

## Run

```bash
pip install -r requirements.txt
cp .env.example .env   # fill SIE_API_KEY and model IDs
python app.py "free Gemini credits"
```

Without a key, `app.py` runs on a local mock so the pipeline shape can
be tested; real SIE calls happen only with a key set.

## Data

`data/deals_sample.json` — 6 sample deals in the same schema as the
72-item radar list. Full list plugs in unchanged.

## Progress

- [x] Framework: SIE client (encode/score/extract), agent pipeline, CLI
- [x] Sample data + README with SIE model map
- [ ] Real SIE key wired in, first live query
- [ ] Demo video showing SIE actually running
- [ ] Pitch deck + Geek Space submission (due Dec 7, 23:59)
