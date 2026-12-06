# DealHound — Pitch Deck (Infer-a-Thon, Track 2: Agentic Engineering)

Team: DealHound · Solo: Mo Chen (陈默) · Repo: https://github.com/cnykj/dealhound

## 1. Problem
AI 免费额度散落在几十个厂商页面里：Google AI Pro、Deepgram、OpenRouter、Groq……
想找“免费 Gemini 额度”得一个个翻，关键词搜不到同义说法（比如“学生免费一年”）。

## 2. Solution — DealHound
用一句话问，返回排好序的羊毛清单。
不是关键词匹配，是语义搜索 + 重排 + 结构化抽取。

## 3. How SIE is used (real calls, not a wrapper)
- `encode` — query 和每条羊毛都向量化 (`sie_client.py: encode()`)
- `score` — 对候选羊毛重排 (`sie_client.py: score()`)
- `extract` — 抽出商家 / 金额 / 截止时间 (`sie_client.py: extract()`)
- 串联：`agent.py: search()`

SIE 模型 ID 不写死在代码里，放在 `.env`（`SIE_EMBED_MODEL` / `SIE_RERANK_MODEL` / `SIE_EXTRACT_MODEL`），
待 $20 SIE 额度到手后填入。无 key 时本地 mock 跑通流程，仅用于测试管线形状。

## 4. Demo (2 min)
`python app.py "free Gemini credits"` → 返回 Top 3 羊毛，带商家、金额、摘要。
视频里会录到 SIE 真实调用（有 key 后），光在 README 提一句不算数。

## 5. Data
`data/deals_sample.json`：6 条样例，结构与雷达 72 条清单一致，可直接替换成全量。
注意：仓库目前缺 `data/deals_sample.json`（只传了 6 个根目录文件），
提交前必须补传，否则 `python app.py` 会因找不到数据文件报错。

## 6. Progress
- [x] 框架：SIE client、agent 管线、CLI、README（含 SIE 模型映射）
- [x] 仓库已公开：https://github.com/cnykj/dealhound
- [ ] 接真 SIE，跑第一次真实查询（等 $20 额度）
- [ ] 录演示视频
- [ ] 交 Geek Space（截止 2026-12-07 23:59，时区未注明，按最严提前交）

## 7. Why this wins
小而真：三处 SIE 调用都在代码里、可验证；数据是用户真实在用的 72 条羊毛；
下一步可直接扩成全量雷达搜索，接进正在做的 App。
