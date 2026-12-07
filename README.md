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
- [x] Real SIE key wired in, first live query (2026-12-07: `BAAI/bge-m3` encode 1024-dim, `Qwen/Qwen3-Reranker-0.6B` score, `urchade/gliner_multi-v2.1` extract; evidence in `evidence/live-sie-20261207.md`)
- [x] Demo video showing SIE actually running (`demo-live.mp4`, 39 s, web UI in live mode + TTS narration; replaces mock `demo-ui.mp4`)
- [ ] Pitch deck + Geek Space submission (due Dec 7, 23:59)
