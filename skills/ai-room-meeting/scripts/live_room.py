#!/usr/bin/env python3
"""AI 회의실 실시간 6축 뉴로심볼릭 협업 워룸 & 듀얼 뷰(해답 모드 / 협업 과정 모드) 렌더러.

시각화 대상 (헌법 곱셈 구조):
  JEV × Gemini Decision 2 × AI-Room-Meeting(
    LUCA[agy] × Claude Code[claude] × Codex[codex] × Aside[aside] × Neurosymbolic Ontology × Deep Twin
  )
"""
import html, http.server, json, os, re, socketserver, subprocess, sys, threading, time, webbrowser

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

AGENT_META = {
    "게이트": {"id": "gate", "name": "JEV × Decision 2", "cli": "OpenRouter × D2(0-tok)", "color": "#06b6d4", "icon": "🧭", "default_role": "이중 게이트 라우터 · 독립 심판"},
    "루카": {"id": "luca", "name": "LUCA (Antigravity)", "cli": "agy", "color": "#3b82f6", "icon": "👑", "default_role": "총괄 오케스트레이터 · 의장"},
    "온톨로지": {"id": "onto", "name": "Ontology × Deep Twin", "cli": "SQLite · Port5050 · Soul", "color": "#ec4899", "icon": "🧬", "default_role": "좌뇌 기호제약 · CEO 암묵지"},
    "클로드": {"id": "claude", "name": "Claude Code", "cli": "claude", "color": "#f59e0b", "icon": "🧠", "default_role": "논리·인과·코드 감사 이사"},
    "어사이드": {"id": "aside", "name": "Aside Browser", "cli": "aside", "color": "#a855f7", "icon": "🌐", "default_role": "로그인 웹 · 유튜브 · 화면 QA"},
    "챗GPT": {"id": "codex", "name": "Codex (ChatGPT)", "cli": "codex", "color": "#10b981", "icon": "📊", "default_role": "수치 재계산 · 크리에이티브 팀장"},
}


def md_to_html_fragment(md_text):
    import exec_report
    return exec_report.md_to_html(md_text or "")


class LiveRoom:
    """스레드 안전한 6축 뉴로심볼릭 협업 상태 저장소 및 로컬 실시간 SSE 중계기."""

    def __init__(self, title, subtitle="", kind="meeting", default_view="answer"):
        self.lock = threading.Lock()
        self.cond = threading.Condition(self.lock)
        self.t0 = time.time()
        self.seq = 0
        self.httpd = None
        self.port = None
        self.url = None
        self.state = {
            "version": 2,
            "kind": kind,
            "default_view": default_view,
            "title": title,
            "subtitle": subtitle,
            "phase": "준비 중",
            "progress": 5,
            "status": "running",
            "started_epoch": self.t0,
            "elapsed": 0.0,
            "gate": {
                "status": "pending",
                "auto_execute": None,
                "audit_id": "",
                "balanced_score": None,
                "product_pct": None,
                "axes": {},
                "high_risk": [],
                "d2_noul": None,
            },
            "agents": {
                k: {
                    "key": k,
                    **v,
                    "role": v["default_role"],
                    "status": "idle",
                    "task": "대기 중",
                    "started_at": None,
                    "last_sec": None,
                    "calls": 0,
                }
                for k, v in AGENT_META.items()
            },
            "links": [],
            "tasks": [],
            "events": [],
            "answer_html": "",
        }

    def _bump(self):
        self.seq += 1
        self.state["seq"] = self.seq
        self.state["elapsed"] = round(time.time() - self.t0, 1)
        self.cond.notify_all()

    def set_roles(self, role_map):
        with self.cond:
            for k, r in role_map.items():
                if k in self.state["agents"]:
                    self.state["agents"][k]["role"] = r.split(".")[0].strip()
            self._bump()

    def set_gate(self, **patch):
        with self.cond:
            self.state["gate"].update(patch)
            self._bump()

    def set_phase(self, phase, progress=None, links=None):
        with self.cond:
            self.state["phase"] = phase
            if progress is not None:
                self.state["progress"] = max(0, min(100, int(progress)))
            if links is not None:
                self.state["links"] = links
            self._bump()

    def set_tasks(self, task_list):
        with self.cond:
            self.state["tasks"] = task_list
            self._bump()

    def update_task(self, task_id, **patch):
        with self.cond:
            for t in self.state["tasks"]:
                if t["id"] == task_id:
                    t.update(patch)
                    break
            self._bump()

    def agent_start(self, agent, status="working", task="작업 중", target=None, link_label=""):
        with self.cond:
            ag = self.state["agents"].get(agent)
            if ag:
                ag["status"] = status
                ag["task"] = task
                ag["started_at"] = round(time.time() - self.t0, 1)
                ag["calls"] += 1
            if target:
                self.state["links"] = [
                    x for x in self.state["links"] if not (x["from"] == agent and x["to"] == target)
                ] + [{"from": agent, "to": target, "label": link_label or task, "kind": status}]
            self._bump()

    def agent_finish(self, agent, ok=True, summary="", detail="", phase=None, target=None, kind="message"):
        with self.cond:
            now_el = round(time.time() - self.t0, 1)
            ag = self.state["agents"].get(agent)
            dur = None
            if ag:
                if ag["started_at"] is not None:
                    dur = max(0.1, round(now_el - ag["started_at"], 1))
                    ag["last_sec"] = round(dur, 1)
                ag["started_at"] = None
                ag["status"] = "done" if ok else "error"
                ag["task"] = (f"완료 ({dur:.1f}초)" if dur is not None else "완료") if ok else "응답 실패"
            self.state["links"] = [x for x in self.state["links"] if x["from"] != agent]
            if summary or detail:
                clean_sum = re.sub(r"\s+", " ", (summary or detail).strip())[:220]
                self.state["events"].append({
                    "id": len(self.state["events"]) + 1,
                    "elapsed": now_el,
                    "duration": dur,
                    "agent": agent,
                    "target": target or "",
                    "phase": phase or self.state["phase"],
                    "ok": bool(ok),
                    "kind": kind,
                    "summary": clean_sum,
                    "detail": (detail or summary or "").strip()[:8000],
                })
            self._bump()

    def add_note(self, agent, summary, detail="", target="", kind="system"):
        with self.cond:
            self.state["events"].append({
                "id": len(self.state["events"]) + 1,
                "elapsed": round(time.time() - self.t0, 1),
                "duration": None,
                "agent": agent,
                "target": target,
                "phase": self.state["phase"],
                "ok": True,
                "kind": kind,
                "summary": summary,
                "detail": detail[:8000],
            })
            self._bump()

    def complete(self, answer_md="", ok=True):
        ans_html = md_to_html_fragment(answer_md) if answer_md else ""
        with self.cond:
            self.state["phase"] = "완료" if ok else "일부 오류로 종료"
            self.state["progress"] = 100
            self.state["status"] = "done" if ok else "error"
            self.state["links"] = []
            self.state["answer_html"] = ans_html
            self._bump()

    def snapshot_json(self):
        with self.lock:
            snap = json.loads(json.dumps(self.state, ensure_ascii=False))
            snap["elapsed"] = round(time.time() - self.t0, 1) if self.state["status"] == "running" else self.state["elapsed"]
            return snap

    def start_server(self, port=0, open_mode="browser", aside_exe=None):
        room = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def do_GET(self):
                if self.path == "/" or self.path.startswith("/?"):
                    body = build_dual_view_html(live_mode=True, default_view="live").encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path.startswith("/api/state"):
                    body = json.dumps(room.snapshot_json(), ensure_ascii=False).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path.startswith("/events"):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Connection", "keep-alive")
                    self.end_headers()
                    last_seq = -1
                    try:
                        while True:
                            with room.cond:
                                if room.seq == last_seq:
                                    room.cond.wait(timeout=1.0)
                                last_seq = room.seq
                            payload = json.dumps(room.snapshot_json(), ensure_ascii=False)
                            self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                            self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, OSError):
                        return
                self.send_response(404)
                self.end_headers()

        class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        self.httpd = ThreadedServer(("127.0.0.1", int(port)), Handler)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

        if open_mode == "aside" and aside_exe:
            try:
                subprocess.Popen([aside_exe, self.url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                webbrowser.open(self.url)
        elif open_mode == "browser":
            try:
                webbrowser.open(self.url)
            except Exception:
                pass
        return self.url

    def stop_server(self, linger_sec=1.5):
        if self.httpd:
            time.sleep(max(0.0, linger_sec))
            try:
                self.httpd.shutdown()
            except Exception:
                pass
            self.httpd = None

    def export_html(self, default_view=None):
        snap = self.snapshot_json()
        if default_view:
            snap["default_view"] = default_view
        return build_dual_view_html(static_state=snap, live_mode=False, default_view=snap["default_view"])


def build_dual_view_html(static_state=None, live_mode=False, default_view="answer"):
    state_json = json.dumps(static_state, ensure_ascii=False).replace("</", "<\\/") if static_state else "null"
    title = html.escape((static_state or {}).get("title") or "AI 회의실 실시간 뉴로심볼릭 워룸 (/ai-room-meeting)")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
:root {{
  --bg:#0b1120; --panel:#111827; --panel2:#1e293b; --ink:#f1f5f9; --sub:#94a3b8; --line:#293548;
  --ok:#22c55e; --err:#ef4444;
  --ans-bg:#f8fafc; --ans-card:#ffffff; --ans-ink:#16202a; --ans-line:#d5dde6; --ans-acc:#0f4c81;
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:15px/1.65 "Pretendard","Noto Sans KR",system-ui,sans-serif; background:var(--bg); color:var(--ink); word-break:keep-all; overflow-wrap:anywhere; }}
body.view-answer {{ background:var(--ans-bg); color:var(--ans-ink); }}
header.topbar {{
  position:sticky; top:0; z-index:40; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between;
  gap:10px; padding:12px 20px; background:rgba(15,23,42,.95); backdrop-filter:blur(10px); border-bottom:1px solid var(--line); color:#f8fafc;
}}
.brand {{ display:flex; align-items:center; gap:10px; min-width:0; }}
.brand-dot {{ width:10px; height:10px; border-radius:50%; background:var(--ok); box-shadow:0 0 12px var(--ok); flex-shrink:0; }}
.brand-dot.running {{ background:#38bdf8; box-shadow:0 0 14px #38bdf8; animation:pulse 1.2s infinite; }}
.brand-title {{ font-weight:700; font-size:.98rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:48vw; }}
.mode-tabs {{ display:flex; gap:5px; background:#090e1a; padding:4px; border-radius:10px; border:1px solid var(--line); }}
.mode-btn {{
  border:0; background:transparent; color:#94a3b8; font:600 .85rem/1 inherit; padding:8px 13px; border-radius:7px; cursor:pointer; transition:.18s; white-space:nowrap;
}}
.mode-btn.active {{ background:#2563eb; color:#fff; box-shadow:0 2px 10px rgba(37,99,235,.4); }}
.meta-pill {{ font-size:.8rem; color:#cbd5e1; background:#1e293b; padding:5px 10px; border-radius:999px; border:1px solid #334155; font-variant-numeric:tabular-nums; white-space:nowrap; }}
@keyframes pulse {{ 0%,100%{{transform:scale(1);opacity:1}} 50%{{transform:scale(1.35);opacity:.55}} }}
@keyframes dash {{ to {{ stroke-dashoffset:-28; }} }}

#arena-view {{ max-width:1260px; margin:0 auto; padding:18px 16px 44px; display:none; }}
body.view-live #arena-view {{ display:block; }}
.gate-strip {{
  background:linear-gradient(90deg,rgba(6,182,212,.13),rgba(59,130,246,.12),rgba(236,72,153,.12));
  border:1px solid #2d3f59; border-radius:13px; padding:10px 15px; margin-bottom:12px;
  display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; font-size:.8rem;
}}
.phase-bar {{
  background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:13px 16px; margin-bottom:16px;
}}
.progress-track {{ width:100%; height:7px; background:#1e293b; border-radius:99px; overflow:hidden; margin-top:8px; }}
.progress-fill {{ height:100%; background:linear-gradient(90deg,#06b6d4,#3b82f6,#ec4899,#10b981); transition:width .4s ease; }}
.replay-btn {{
  border:1px solid #475569; background:#1e293b; color:#e2e8f0; padding:6px 11px; border-radius:8px; font:600 .8rem inherit; cursor:pointer; white-space:nowrap;
}}
.replay-btn:hover {{ background:#334155; }}
.arena-grid {{ display:grid; grid-template-columns:1.12fr .88fr; gap:16px; align-items:start; }}
@media(max-width:960px) {{ .arena-grid {{ grid-template-columns:1fr; }} .brand-title {{ max-width:80vw; }} }}

.stage-card, .feed-card {{ background:var(--panel); border:1px solid var(--line); border-radius:16px; padding:15px; min-width:0; overflow:hidden; }}
.network-wrap {{ position:relative; width:100%; aspect-ratio:16/11.5; min-height:340px; background:radial-gradient(circle at 50% 50%, rgba(37,99,235,.14), transparent 70%); border-radius:12px; border:1px solid #1f2a3d; overflow:hidden; }}
svg.synapse {{ position:absolute; inset:0; width:100%; height:100%; pointer-events:none; }}
.beam-idle {{ stroke:#243146; stroke-width:1.4; stroke-dasharray:4 5; }}
.beam-active {{ stroke-width:3.1; stroke-dasharray:8 6; animation:dash .75s linear infinite; filter:drop-shadow(0 0 6px currentColor); }}

.node {{
  position:absolute; transform:translate(-50%,-50%); width:30.5%; max-width:195px; background:rgba(17,24,39,.94);
  border:1.5px solid #334155; border-radius:12px; padding:8px 10px; transition:.25s; box-shadow:0 6px 16px rgba(0,0,0,.35); min-width:0;
}}
.node.pos-게이트 {{ left:18%; top:24%; }}
.node.pos-루카 {{ left:50%; top:18%; }}
.node.pos-온톨로지 {{ left:82%; top:24%; }}
.node.pos-클로드 {{ left:18%; top:76%; }}
.node.pos-어사이드 {{ left:50%; top:82%; }}
.node.pos-챗GPT {{ left:82%; top:76%; }}
.node.st-working, .node.st-reviewing, .node.st-judging {{ transform:translate(-50%,-50%) scale(1.03); }}
.node-head {{ display:flex; align-items:center; justify-content:space-between; gap:4px; font-weight:700; font-size:.81rem; }}
.node-name {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.node-role {{ font-size:.7rem; color:var(--sub); margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.node-task {{ margin-top:5px; font-size:.72rem; padding:3px 7px; border-radius:6px; background:#1e293b; color:#e2e8f0; display:flex; justify-content:space-between; gap:5px; font-variant-numeric:tabular-nums; }}
.node-task span {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.badge-st {{ font-size:.66rem; padding:2px 6px; border-radius:99px; font-weight:700; white-space:nowrap; flex-shrink:0; }}

.dag-box {{ margin-top:12px; display:grid; gap:7px; }}
.dag-item {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; padding:8px 11px; border-radius:10px; background:#172033; border:1px solid #283548; font-size:.81rem; }}

.feed-head {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:10px; }}
.feed-list {{ display:flex; flex-direction:column; gap:9px; max-height:640px; overflow-y:auto; padding-right:3px; }}
.bubble {{ background:#172033; border:1px solid #293548; border-left:4px solid #3b82f6; border-radius:11px; padding:10px 12px; }}
.bubble-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:6px; font-size:.76rem; color:var(--sub); margin-bottom:4px; }}
.bubble-who {{ font-weight:700; color:#f8fafc; font-size:.84rem; }}
.bubble-sum {{ font-size:.86rem; color:#e2e8f0; line-height:1.54; }}
details.bubble-more {{ margin-top:5px; font-size:.8rem; color:#cbd5e1; }}
details.bubble-more summary {{ cursor:pointer; color:#60a5fa; user-select:none; }}
details.bubble-more pre {{ white-space:pre-wrap; background:#0b1120; padding:9px; border-radius:8px; border:1px solid #263246; max-height:260px; overflow-y:auto; margin:5px 0 0; font-family:Consolas,monospace; font-size:.78rem; }}

#answer-view {{ display:none; max-width:920px; margin:24px auto 48px; padding:0 16px; }}
body.view-answer #answer-view {{ display:block; }}
.answer-card {{ background:var(--ans-card); border:1px solid var(--ans-line); border-radius:15px; padding:30px 34px; box-shadow:0 6px 24px rgba(15,35,55,.06); min-width:0; overflow:hidden; }}
.answer-card h1 {{ font-size:1.58em; margin-top:0; color:var(--ans-acc); border-bottom:2px solid #eaf2fa; padding-bottom:11px; }}
.answer-card h2 {{ font-size:1.18em; margin-top:1.8em; color:#123456; border-left:4px solid var(--ans-acc); padding-left:10px; }}
.answer-card blockquote {{ margin:14px 0; padding:12px 16px; background:#f0f6fc; border-left:4px solid #0f4c81; border-radius:8px; font-size:.92em; }}
.answer-card table {{ border-collapse:collapse; width:100%; font-size:.9em; margin:14px 0; display:block; overflow-x:auto; }}
.answer-card td, .answer-card th {{ border:1px solid var(--ans-line); padding:8px 10px; text-align:left; vertical-align:top; }}
.answer-card th {{ background:#eaf2fa; font-weight:700; }}
.answer-card pre, .answer-card code {{ font-family:Consolas,monospace; font-size:.88em; background:#f1f4f8; border-radius:5px; }}
.answer-card pre {{ padding:11px; overflow-x:auto; }}
.answer-card code {{ padding:2px 5px; }}
@media(max-width:640px) {{
  header.topbar {{ padding:10px 12px; }}
  .mode-btn {{ padding:7px 9px; font-size:.78rem; }}
  .answer-card {{ padding:18px 14px; }}
  .network-wrap {{ aspect-ratio:3/3.6; min-height:360px; }}
  .node {{ width:31.5%; padding:6px 7px; }}
  .node-head {{ font-size:.72rem; }}
}}
</style>
</head>
<body class="view-{default_view}">
<header class="topbar">
  <div class="brand">
    <span id="live-dot" class="brand-dot"></span>
    <span id="top-title" class="brand-title">{title}</span>
  </div>
  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
    <span id="top-timer" class="meta-pill">0.0초</span>
    <div class="mode-tabs" role="tablist">
      <button id="btn-answer" class="mode-btn" onclick="setView('answer')">⚡ 해답 중심 보기</button>
      <button id="btn-live" class="mode-btn" onclick="setView('live')">🎬 AI 협업 과정 보기</button>
    </div>
  </div>
</header>

<section id="arena-view">
  <div id="gate-strip" class="gate-strip">
    <div><strong>🛡️ 곱셈 헌법:</strong> <code>JEV × Gemini Decision 2 × AI-Room(LUCA × Claude × Codex × Aside) × Ontology × Deep Twin</code></div>
    <div id="gate-metrics" style="color:#38bdf8;font-weight:700">Dual-Gate 대기 중...</div>
  </div>

  <div class="phase-bar">
    <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
      <div>
        <span style="font-size:.75rem;color:#38bdf8;font-weight:700;letter-spacing:.04em">CURRENT STAGE</span>
        <div id="phase-text" style="font-size:1.03rem;font-weight:700;margin-top:1px">준비 중</div>
      </div>
      <button id="btn-replay" class="replay-btn" onclick="startReplay()" style="display:none">▶ 협업 과정 리플레이</button>
    </div>
    <div class="progress-track"><div id="progress-fill" class="progress-fill" style="width:5%"></div></div>
  </div>

  <div class="arena-grid">
    <div class="stage-card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:9px;gap:8px">
        <strong style="font-size:.93rem">6축 뉴로심볼릭 실시간 협업 토폴로지</strong>
        <span id="active-links-label" style="font-size:.76rem;color:var(--sub)">대기 중</span>
      </div>
      <div class="network-wrap">
        <svg class="synapse" viewBox="0 0 600 430" preserveAspectRatio="none">
          <defs>
            <marker id="arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8"></path>
            </marker>
          </defs>
          <line x1="108" y1="103" x2="300" y2="77" class="beam-idle"/>
          <line x1="492" y1="103" x2="300" y2="77" class="beam-idle"/>
          <line x1="492" y1="103" x2="108" y2="103" class="beam-idle"/>
          <line x1="300" y1="77" x2="108" y2="327" class="beam-idle"/>
          <line x1="300" y1="77" x2="492" y2="327" class="beam-idle"/>
          <line x1="300" y1="77" x2="300" y2="352" class="beam-idle"/>
          <line x1="108" y1="327" x2="492" y2="327" class="beam-idle"/>
          <line x1="300" y1="352" x2="108" y2="327" class="beam-idle"/>
          <line x1="300" y1="352" x2="492" y2="327" class="beam-idle"/>
          <g id="active-beams"></g>
        </svg>
        <div id="nodes-layer"></div>
      </div>
      <div id="dag-box" class="dag-box"></div>
    </div>

    <div class="feed-card">
      <div class="feed-head">
        <strong style="font-size:.93rem">실시간 게이트 · 발언 · 교차검수 피드</strong>
        <span id="event-count" style="font-size:.76rem;color:var(--sub)">0건</span>
      </div>
      <div id="feed-list" class="feed-list"></div>
    </div>
  </div>
</section>

<main id="answer-view">
  <div class="answer-card">
    <div id="answer-body">
      <p style="color:#64748b">최종 해답을 종합하는 중입니다. 상단 <strong>[🎬 AI 협업 과정 보기]</strong> 탭에서 6축 실시간 협업 현황을 확인하실 수 있습니다.</p>
    </div>
  </div>
</main>

<script>
const STATIC_STATE = {state_json};
const LIVE_MODE = {"true" if live_mode else "false"};
const COORDS = {{ "게이트":[108,103], "루카":[300,77], "온톨로지":[492,103], "클로드":[108,327], "어사이드":[300,352], "챗GPT":[492,327] }};
const COLORS = {{ "게이트":"#06b6d4", "루카":"#3b82f6", "온톨로지":"#ec4899", "클로드":"#f59e0b", "어사이드":"#a855f7", "챗GPT":"#10b981" }};
const STATUS_KO = {{ idle:"대기", working:"가동", reviewing:"검수", judging:"심판", done:"완료", error:"오류" }};

let curState = STATIC_STATE;
let curView = "{default_view}";
let replayTimer = null;
let renderedSeq = -1;
let sseConnected = false;

function setView(v) {{
  curView = v;
  document.body.className = "view-" + v;
  document.getElementById("btn-answer").classList.toggle("active", v === "answer");
  document.getElementById("btn-live").classList.toggle("active", v === "live");
}}
setView(curView);

function esc(s) {{ const d = document.createElement("div"); d.textContent = s || ""; return d.innerHTML; }}

function tickTimersOnly(st) {{
  if (!st) return;
  const running = st.status === "running" && replayTimer === null;
  const nowSec = running ? ((Date.now()/1000) - st.started_epoch) : (st.elapsed || 0);
  document.getElementById("top-timer").textContent = (running ? "🔴 LIVE · " : "✅ 완료 · ") + Math.max(0, nowSec).toFixed(1) + "초";
  if (running) {{
    Object.values(st.agents || {{}}).forEach(ag => {{
      const el = document.getElementById("dur-" + ag.key);
      if (el && ["working","reviewing","judging"].includes(ag.status) && ag.started_at != null) {{
        el.textContent = Math.max(0, nowSec - ag.started_at).toFixed(1) + "s";
      }}
    }});
  }}
}}

function render(st, maxEvents) {{
  if (!st) return;
  document.getElementById("top-title").textContent = st.title || "AI 회의실";
  const running = st.status === "running" && replayTimer === null;
  document.getElementById("live-dot").classList.toggle("running", running);
  const nowSec = running ? ((Date.now()/1000) - st.started_epoch) : (st.elapsed || 0);
  document.getElementById("top-timer").textContent = (running ? "🔴 LIVE · " : "✅ 완료 · ") + Math.max(0, nowSec).toFixed(1) + "초";
  document.getElementById("phase-text").textContent = st.phase || "";
  document.getElementById("progress-fill").style.width = (st.progress || 0) + "%";
  document.getElementById("btn-replay").style.display = (!running && (st.events || []).length > 0) ? "inline-block" : "none";

  const g = st.gate || {{}};
  if (g.status && g.status !== "pending") {{
    const sc = g.balanced_score != null ? ` · 곱셈 신뢰지수 ${{g.balanced_score}}/100 (순수곱 ${{g.product_pct}}%)` : "";
    const noul = g.d2_noul != null ? ` · D2 noul=${{g.d2_noul}}` : "";
    document.getElementById("gate-metrics").textContent = `[${{g.status}}]${{sc}}${{noul}}`;
  }}

  document.getElementById("nodes-layer").innerHTML = Object.values(st.agents || {{}}).map(ag => {{
    const col = COLORS[ag.key] || "#3b82f6";
    const active = ["working","reviewing","judging"].includes(ag.status);
    const liveDur = (active && ag.started_at != null && running) ? Math.max(0, nowSec - ag.started_at).toFixed(1) + "s" : (ag.last_sec != null ? ag.last_sec + "s" : "");
    const border = active ? col : (ag.status === "error" ? "#ef4444" : "#334155");
    const glow = active ? `0 0 18px ${{col}}66` : "0 6px 16px rgba(0,0,0,.35)";
    return `<div class="node pos-${{ag.key}} st-${{ag.status}}" style="border-color:${{border}};box-shadow:${{glow}}">
      <div class="node-head">
        <span class="node-name">${{ag.icon}} ${{esc(ag.name)}}</span>
        <span class="badge-st" style="background:${{col}}26;color:${{col}};border:1px solid ${{col}}66">${{STATUS_KO[ag.status] || ag.status}}</span>
      </div>
      <div class="node-role">${{esc(ag.role)}} · <code>${{esc(ag.cli)}}</code></div>
      <div class="node-task"><span>${{esc(ag.task)}}</span><strong id="dur-${{ag.key}}">${{liveDur}}</strong></div>
    </div>`;
  }}).join("");

  const links = st.links || [];
  document.getElementById("active-links-label").textContent = links.length ? links.map(l => `${{l.from}} → ${{l.to}} (${{l.label}})`).join(" · ") : (running ? "병렬 처리 중" : "6축 곱셈 검증 완료");
  document.getElementById("active-beams").innerHTML = links.map(l => {{
    const a = COORDS[l.from] || [300,200], b = COORDS[l.to] || [300,200];
    const col = COLORS[l.from] || "#38bdf8";
    const mx = (a[0]+b[0])/2, my = (a[1]+b[1])/2 - 8;
    return `<g style="color:${{col}}">
      <line x1="${{a[0]}}" y1="${{a[1]}}" x2="${{b[0]}}" y2="${{b[1]}}" stroke="${{col}}" class="beam-active" marker-end="url(#arrow)"/>
      <text x="${{mx}}" y="${{my}}" fill="#f8fafc" font-size="12" font-weight="700" text-anchor="middle" style="paint-order:stroke;stroke:#0b1120;stroke-width:4px">${{esc(l.label)}}</text>
    </g>`;
  }}).join("");

  const tasks = st.tasks || [];
  document.getElementById("dag-box").innerHTML = tasks.map(t => `<div class="dag-item">
    <div><strong>${{esc(t.id)}}</strong> → <code>${{esc(t.output)}}</code> <span style="color:#94a3b8">(${{esc(t.maker)}} 제작 / ${{esc(t.reviewer)}} 검수${{t.referee ? " / 심판 " + esc(t.referee) : ""}})</span></div>
    <span style="font-weight:700;color:${{t.status.startsWith('합격')?'#22c55e':t.status.includes('실패')||t.status.includes('문제')?'#f59e0b':'#38bdf8'}}">${{esc(t.status)}}</span>
  </div>`).join("");

  const evs = (st.events || []).slice(0, maxEvents == null ? undefined : maxEvents);
  document.getElementById("event-count").textContent = evs.length + "건";
  document.getElementById("feed-list").innerHTML = evs.slice().reverse().map(ev => {{
    const col = COLORS[ev.agent] || "#3b82f6";
    const arrow = ev.target ? ` → <strong>${{esc(ev.target)}}</strong>` : "";
    const durTxt = ev.duration != null ? ` (${{ev.duration}}s)` : "";
    const more = (ev.detail && ev.detail.length > ev.summary.length)
      ? `<details class="bubble-more"><summary>상세 보기</summary><pre>${{esc(ev.detail)}}</pre></details>` : "";
    return `<div class="bubble" style="border-left-color:${{col}}">
      <div class="bubble-top">
        <span class="bubble-who" style="color:${{col}}">${{esc(ev.agent)}}${{arrow}} <span style="font-weight:400;color:#94a3b8">· ${{esc(ev.phase)}}</span></span>
        <span>+${{ev.elapsed}}s${{durTxt}}</span>
      </div>
      <div class="bubble-sum">${{esc(ev.summary)}}</div>
      ${{more}}
    </div>`;
  }}).join("") || `<div style="color:#64748b;font-size:.85rem;padding:12px">6축 엔진 가동을 시작합니다...</div>`;

  if (st.answer_html) {{
    document.getElementById("answer-body").innerHTML = st.answer_html;
    document.getElementById("btn-answer").innerHTML = "⚡ 해답 중심 보기 ✅";
  }}
}}

function startReplay() {{
  if (!curState || !(curState.events || []).length) return;
  if (replayTimer) clearInterval(replayTimer);
  setView("live");
  let idx = 0;
  const total = curState.events.length;
  replayTimer = setInterval(() => {{
    idx++;
    const ev = curState.events[idx - 1];
    const mock = JSON.parse(JSON.stringify(curState));
    mock.status = idx < total ? "running" : "done";
    mock.phase = ev ? `[리플레이 ${{idx}}/${{total}}] ${{ev.phase}}` : curState.phase;
    mock.progress = Math.round((idx / total) * 100);
    mock.links = (ev && ev.target) ? [{{from: ev.agent, to: ev.target, label: ev.phase}}] : [];
    Object.values(mock.agents).forEach(a => {{ a.status = (ev && a.key === ev.agent && idx < total) ? "working" : "done"; }});
    render(mock, idx);
    if (idx >= total) {{ clearInterval(replayTimer); replayTimer = null; setTimeout(() => render(curState), 700); }}
  }}, 850);
}}

if (STATIC_STATE) {{ renderedSeq = STATIC_STATE.seq || 0; render(STATIC_STATE); }}

if (LIVE_MODE) {{
  // 250ms 주기로는 초시계 텍스트만 경량 갱신하여 펼쳐 둔 <details>가 닫히거나 DOM이 깜빡이는 현상 원천 차단
  setInterval(() => {{ if (curState && curState.status === "running" && !replayTimer) tickTimersOnly(curState); }}, 250);
  try {{
    const es = new EventSource("/events");
    es.onopen = () => {{ sseConnected = true; }};
    es.onmessage = e => {{
      sseConnected = true;
      const next = JSON.parse(e.data);
      curState = next;
      if (!replayTimer && next.seq !== renderedSeq) {{ renderedSeq = next.seq; render(next); }}
    }};
    es.onerror = () => {{ sseConnected = false; es.close(); }};
  }} catch (_) {{ sseConnected = false; }}
  // SSE 연결이 끊어졌을 때만 폴백 폴링 가동
  setInterval(async () => {{
    if (sseConnected) return;
    try {{
      const r = await fetch("/api/state", {{cache:"no-store"}});
      if (r.ok) {{
        const next = await r.json();
        curState = next;
        if (!replayTimer && next.seq !== renderedSeq) {{ renderedSeq = next.seq; render(next); }}
      }}
    }} catch (_) {{}}
  }}, 1500);
}}
</script>
</body>
</html>"""
