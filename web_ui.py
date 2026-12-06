"""DealHound minimal web UI — stdlib only, no new dependencies.

Run:  python3 web_ui.py          (from this directory)
Then: http://127.0.0.1:8765/
  /               search page
  /api/search?q=  calls agent.search() and returns JSON

Thin shell over the existing agent: agent.py / sie_client.py are untouched.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# agent.load_deals() reads "data/deals_sample.json" relative to the cwd,
# so always run from this script's directory.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import search  # noqa: E402
import sie_client  # noqa: E402

PORT = 8765

SIE_STEPS = [
    {"step": "encode", "label": "1. encode — 把问题和每条羊毛向量化",
     "where": "sie_client.py: encode()"},
    {"step": "score", "label": "2. score — 对候选羊毛重排",
     "where": "sie_client.py: score()"},
    {"step": "extract", "label": "3. extract — 抽出商家 / 金额 / 截止时间",
     "where": "sie_client.py: extract()"},
]


def build_payload(query):
    results = search(query)
    return {
        "query": query,
        "mode": "live" if sie_client.KEY else "mock",
        "mode_note": ("live SIE key 已接入" if sie_client.KEY
                      else "mock 模式：无真 SIE key，sie_client 走 deterministic mock"),
        "steps": SIE_STEPS,
        "orchestrated_by": "agent.py: search()",
        "results": [
            {
                "title": d.get("title"),
                "provider": d.get("provider"),
                "amount": d.get("amount"),
                "summary": d.get("summary"),
                "entities": d.get("entities"),
            }
            for d in results
        ],
    }


PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DealHound — SIE 搜羊毛</title>
<style>
  body { font-family: system-ui, -apple-system, sans-serif; margin: 0 auto;
         max-width: 720px; padding: 24px 16px; color: #1a1a1a; }
  h1 { font-size: 22px; margin: 0 0 4px; }
  p.sub { color: #666; margin: 0 0 20px; font-size: 14px; }
  form { display: flex; gap: 8px; }
  input { flex: 1; font-size: 16px; padding: 10px 12px;
          border: 1px solid #ccc; border-radius: 8px; }
  button { font-size: 16px; padding: 10px 18px; border: 0; border-radius: 8px;
           background: #111; color: #fff; cursor: pointer; }
  #steps { list-style: none; padding: 0; margin: 20px 0; }
  #steps li { padding: 8px 10px; border: 1px solid #e5e5e5; border-radius: 8px;
              margin-bottom: 6px; font-size: 14px; color: #888; }
  #steps li.done { color: #1a1a1a; border-color: #9ec49e; background: #f0f7f0; }
  #steps li .where { color: #999; font-size: 12px; }
  #mode { font-size: 13px; color: #b26a00; margin: 4px 0 0; }
  .card { border: 1px solid #e5e5e5; border-radius: 10px; padding: 14px;
          margin-bottom: 12px; }
  .card h2 { font-size: 17px; margin: 0 0 6px; }
  .card .meta { font-size: 14px; margin: 0 0 6px; }
  .card .meta b { margin-right: 12px; }
  .card p { font-size: 14px; color: #444; margin: 0; }
  .card .ents { font-size: 12px; color: #888; margin-top: 8px; }
  #status { color: #666; font-size: 14px; margin: 16px 0; }
</style>
</head>
<body>
<h1>DealHound</h1>
<p class="sub">用一句话搜 AI 羊毛 — SIE 语义搜索 + 重排 + 结构化抽取（Agent 工程赛道）</p>
<form id="f">
  <input id="q" type="text" value="free Gemini credits" aria-label="搜索">
  <button type="submit">搜索</button>
</form>
<ul id="steps"></ul>
<p id="mode"></p>
<div id="status">输入问题，点搜索，下方出现 Top 3 结果卡片。</div>
<div id="results"></div>
<script>
const STEPS = [
  {step: "encode", label: "1. encode — 把问题和每条羊毛向量化", where: "sie_client.py: encode()"},
  {step: "score", label: "2. score — 对候选羊毛重排", where: "sie_client.py: score()"},
  {step: "extract", label: "3. extract — 抽出商家 / 金额 / 截止时间", where: "sie_client.py: extract()"}
];
function renderSteps(done) {
  document.getElementById("steps").innerHTML = STEPS.map(s =>
    `<li class="${done ? "done" : ""}">${done ? "✓ " : "○ "}${s.label}
     <span class="where">${s.where}</span></li>`).join("");
}
function expiry(e) {
  if (!e) return "未注明";
  return e.expiry || "未注明";
}
renderSteps(false);
document.getElementById("f").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const q = document.getElementById("q").value.trim() || "free Gemini credits";
  document.getElementById("status").textContent = "搜索中…";
  document.getElementById("results").innerHTML = "";
  renderSteps(false);
  const r = await fetch("/api/search?q=" + encodeURIComponent(q));
  const data = await r.json();
  renderSteps(true);
  document.getElementById("mode").textContent = data.mode_note || "";
  document.getElementById("status").textContent =
    `“${data.query}” 的 Top ${data.results.length} 结果（agent.py: search() 串联 SIE 三步）`;
  document.getElementById("results").innerHTML = data.results.map((d, i) =>
    `<div class="card"><h2>${i + 1}. ${d.title}</h2>
     <p class="meta"><b>${d.provider}</b><b>${d.amount}</b>截止：${expiry(d.entities)}</p>
     <p>${d.summary}</p>
     <p class="ents">extract: ${JSON.stringify(d.entities)}</p></div>`).join("");
});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal quiet
        pass

    def _send(self, code, body, ctype):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif parsed.path == "/api/search":
            q = parse_qs(parsed.query).get("q", ["free Gemini credits"])[0]
            try:
                payload = build_payload(q)
            except Exception as exc:  # noqa: BLE001 - surface as JSON error
                self._send(500, json.dumps({"error": str(exc)}),
                           "application/json; charset=utf-8")
                return
            self._send(200, json.dumps(payload, ensure_ascii=False),
                       "application/json; charset=utf-8")
        else:
            self._send(404, "not found", "text/plain; charset=utf-8")


if __name__ == "__main__":
    print(f"DealHound UI: http://127.0.0.1:{PORT}/  (Ctrl+C 停止)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
