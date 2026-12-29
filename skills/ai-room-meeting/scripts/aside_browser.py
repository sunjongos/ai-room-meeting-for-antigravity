#!/usr/bin/env python3
"""Aside Browser 연동 모듈 (Antigravity LUCA /ai-room-meeting 전용).
- doctor   : Aside CLI 설치, 메모리 경로, 브라우저 연결 가능 여부 점검
- memory   : Aside 로컬 메모리 검색 (읽기 전용, PII 마스킹 지원)
- research : Aside 에이전트(`aside exec --permission guard`)로 로그인 기반 웹 조사 수행
- youtube  : YOUTUBE_API_KEY 없이 Aside REPL로 유튜브 영상·설명 실시간 조사
- snap     : Aside REPL로 로컬 HTML/URL의 PC(1280x800)·폰(390x844) 화면 촬영 및 가로 넘침·깨진 이미지·JS 오류 검수 (실패 시 snap.js 자동 폴백)
"""
import argparse, base64, contextlib, functools, http.server, json, os, pathlib, re, shutil, signal, socketserver, subprocess, sys, threading

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

ASIDE_DEFAULT_WIN = pathlib.Path.home() / "AppData/Local/Aside/CLI/current/aside.exe"


def aside_exe():
    found = shutil.which("aside")
    if found:
        return found
    if os.name == "nt" and ASIDE_DEFAULT_WIN.is_file():
        return str(ASIDE_DEFAULT_WIN)
    return None


def _env():
    e = dict(os.environ)
    e["PYTHONUTF8"] = "1"
    return e


def run_proc(cmd, stdin=None, timeout=60):
    """Aside CLI 타임아웃 시 손자 프로세스까지 안전 종료하는 실행기."""
    kw = dict(
        stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace", env=_env(),
    )
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    p = subprocess.Popen(cmd, **kw)
    try:
        out, err = p.communicate(stdin, timeout=timeout)
        return p.returncode, out or "", err or ""
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, timeout=15)
        else:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(p.pid, signal.SIGKILL)
        with contextlib.suppress(Exception):
            p.communicate(timeout=5)
        return -1, "", f"시간 초과({timeout}초)"


def parse_repl_json(raw):
    """aside repl --json 출력에서 텍스트와 에러를 추출한다."""
    for m in re.finditer(r"\{", raw or ""):
        try:
            obj, _ = json.JSONDecoder().raw_decode(raw[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict) and "run" in obj:
            run = obj["run"] or {}
            texts = [c.get("text", "") for c in (run.get("content") or []) if isinstance(c, dict)]
            return "\n".join(texts), run.get("error")
    return raw or "", None


def doctor_info():
    exe = aside_exe()
    mem_dir = pathlib.Path.home() / ".aside"
    if not exe:
        return {"ok": False, "exe": None, "version": None, "memory": mem_dir.is_dir(), "todo": "Aside 브라우저 및 CLI 설치 필요"}
    try:
        rc, out_s, err_s = run_proc([exe, "--version"], stdin=None, timeout=15)
        both = (out_s or err_s).strip()
        ver = both.splitlines()[0] if both else "확인됨"
        ok = rc == 0
    except (OSError, subprocess.SubprocessError) as e:
        return {"ok": False, "exe": exe, "version": None, "memory": mem_dir.is_dir(), "todo": f"실행 오류: {type(e).__name__}"}
    return {"ok": ok, "exe": exe, "version": ver, "memory": mem_dir.is_dir(), "todo": "-" if ok else "aside login 확인"}


def memory_search(query, limit=5):
    exe = aside_exe()
    if not exe:
        return False, "Aside CLI가 설치되어 있지 않습니다."
    try:
        rc, out_s, err_s = run_proc([exe, "memory", "search", query, "--json"], stdin=None, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        return False, f"Aside 메모리 조회 실패: {e}"
    raw = out_s.strip()
    if rc != 0 or not raw:
        return False, (err_s or raw or "검색 결과 없음").strip()[-400:]
    for m in re.finditer(r"[\[\{]", raw):
        try:
            data, _ = json.JSONDecoder().raw_decode(raw[m.start():])
            break
        except ValueError:
            data = None
    else:
        data = None
    if isinstance(data, dict):
        items = data.get("results") or data.get("matches") or data.get("items") or [data]
    elif isinstance(data, list):
        items = data
    else:
        return True, raw[:4000]
    lines = []
    for item in items[:limit]:
        if isinstance(item, dict):
            path = item.get("path") or item.get("file") or "memory"
            snippet = (item.get("snippet") or item.get("content") or item.get("summary") or json.dumps(item, ensure_ascii=False)).strip()
            lines.append(f"- **[{path}]** {snippet[:600]}")
        else:
            lines.append(f"- {str(item)[:600]}")
    return True, "\n".join(lines) if lines else "(일치하는 Aside 메모리 항목 없음)"


def web_research(prompt, effort="medium", timeout=240):
    """Aside 에이전트(Guard 권한)로 로그인된 브라우저 조사를 위임한다."""
    exe = aside_exe()
    if not exe:
        return False, "Aside CLI가 설치되어 있지 않습니다."
    cmd = [exe, "exec", "--json", "--permission", "guard", "--effort", effort, prompt]
    try:
        rc, out_s, err_s = run_proc(cmd, stdin=None, timeout=timeout)
    except OSError as e:
        return False, f"Aside 실행 실패: {e}"
    if rc == -1 and "시간 초과" in err_s:
        return False, f"Aside 웹 조사 {err_s}"
    raw = out_s.strip()
    for m in re.finditer(r"\{", raw):
        try:
            obj, _ = json.JSONDecoder().raw_decode(raw[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict):
            ans = obj.get("answer") or obj.get("result") or obj.get("output") or obj.get("text")
            if isinstance(ans, str) and ans.strip():
                sid = obj.get("sessionId") or obj.get("id") or ""
                hdr = f"(Aside 세션: {sid})\n" if sid else ""
                return True, hdr + ans.strip()
    if rc == 0 and raw:
        return True, raw[:8000]
    return False, (err_s or raw or "Aside 빈 응답").strip()[-500:]


def youtube_research(query, max_results=5, details_top=2, timeout=90):
    """YOUTUBE_API_KEY 없이 Aside 브라우저 REPL로 유튜브 검색 및 상위 영상 설명을 수집한다."""
    exe = aside_exe()
    if not exe:
        return False, "Aside CLI가 설치되어 있지 않습니다."
    js = f"""
const q = {json.dumps(query, ensure_ascii=False)};
const maxResults = {int(max_results)};
const detailsTop = {int(details_top)};
const results = [];
try {{
  await openTab("https://www.youtube.com/results?search_query=" + encodeURIComponent(q));
  const items = await page.locator("ytd-video-renderer").evaluateAll((els, lim) => els.slice(0, lim).map(el => {{
    const a = el.querySelector("#video-title");
    const ch = el.querySelector("#channel-info #text a, ytd-channel-name a");
    const meta = Array.from(el.querySelectorAll("#metadata-line span")).map(s => s.textContent.trim()).filter(Boolean).join(" · ");
    const snippet = Array.from(el.querySelectorAll(".metadata-snippet-text, #description-text")).map(s => s.textContent.trim()).filter(Boolean).join(" ");
    const href = a ? a.getAttribute("href") : "";
    return {{
      title: a ? a.textContent.trim() : "",
      url: href ? new URL(href, "https://www.youtube.com").href.split("&pp=")[0] : "",
      channel: ch ? ch.textContent.trim() : "",
      meta,
      snippet
    }};
  }}), maxResults);
  await closeTab(tabs[tabs.length - 1]);
  for (let i = 0; i < items.length; i++) {{
    const it = items[i];
    if (i < detailsTop && it.url) {{
      await openTab(it.url);
      const extra = await page.evaluate(() => ({{
        metaDesc: document.querySelector('meta[name="description"]')?.content || "",
        expanded: (document.querySelector('#description-inline-expander')?.innerText || "").slice(0, 700)
      }}));
      it.detail = [extra.metaDesc, extra.expanded].filter(Boolean).join(" | ");
      await closeTab(tabs[tabs.length - 1]);
    }}
    results.push(it);
  }}
  console.log("ASIDE_YT_JSON:" + JSON.stringify(results));
}} finally {{
  while (tabs.length > 0) {{
    try {{ await closeTab(tabs[tabs.length - 1]); }} catch (_) {{ break; }}
  }}
}}
"""
    try:
        rc, out_s, err_s = run_proc([exe, "repl", "--json", "--file", "-"], stdin=js, timeout=timeout)
    except OSError as e:
        return False, f"Aside REPL 실행 실패: {e}"
    if rc == -1 and "시간 초과" in err_s:
        return False, f"Aside 유튜브 조사 {err_s}"
    text, err = parse_repl_json(out_s)
    m = re.search(r"ASIDE_YT_JSON:(\[.*\])", text)
    if not m:
        return False, (err or err_s or text or "유튜브 검색 파싱 실패").strip()[-500:]
    items = json.loads(m.group(1))
    if not items:
        return True, f"유튜브 검색어 '{query}'에 대한 결과가 없습니다."
    out = [f"### Aside 유튜브 실시간 조사: `{query}`"]
    for idx, it in enumerate(items, 1):
        out.append(f"{idx}. **{it.get('title', '(제목 없음)')}** — {it.get('channel', '-')}" + (f" ({it['meta']})" if it.get("meta") else ""))
        if it.get("url"):
            out.append(f"   - URL: {it['url']}")
        desc = (it.get("detail") or it.get("snippet") or "").replace("\n", " ").strip()
        if desc:
            out.append(f"   - 요약/설명: {desc[:500]}")
    return True, "\n".join(out)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


@contextlib.contextmanager
def _serve_local_file(file_path):
    """로컬 HTML 파일을 Aside 브라우저가 읽을 수 있도록 127.0.0.1 임시 포트로 서빙한다."""
    root = str(file_path.parent.resolve())
    handler = functools.partial(_QuietHandler, directory=root)
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        try:
            from urllib.parse import quote
            yield f"http://127.0.0.1:{port}/{quote(file_path.name)}"
        finally:
            httpd.shutdown()


def snap(target, out_dir, fallback_node=True):
    """Aside REPL로 PC(1280x800)·폰(390x844) 화면을 찍고 넘침·깨진 이미지·오류를 점검한다."""
    out_dir = pathlib.Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    is_url = bool(re.match(r"^https?://", str(target), re.I))
    file_path = None if is_url else pathlib.Path(target).resolve()
    if file_path and not file_path.is_file():
        return 1, f"파일 없음: {file_path}"

    exe = aside_exe()
    if exe:
        ctx = contextlib.nullcontext(str(target)) if is_url else _serve_local_file(file_path)
        with ctx as url:
            js = f"""
const targetUrl = {json.dumps(url)};
const report = [];
try {{
  await openTab(targetUrl);
  for (const [name, width, height] of [["PC", 1280, 800], ["폰", 390, 844]]) {{
    await page.setViewportSize({{ width, height }});
    await page.reload({{ waitUntil: "load" }});
    const metrics = await page.evaluate(async () => {{
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      const over = Math.max(0, document.documentElement.scrollWidth - window.innerWidth);
      const brokenImgs = Array.from(document.querySelectorAll("img"))
        .filter(img => !img.complete || img.naturalWidth === 0)
        .map(img => img.getAttribute("src") || "(src 없음)");
      const textLen = (document.body?.innerText || "").trim().length;
      return {{ over, brokenImgs, textLen }};
    }});
    const buf = await page.screenshot({{ fullPage: false, type: "png" }});
    report.push({{ name, width, height, ...metrics, errors: [], b64: buf.toString("base64") }});
  }}
  console.log("ASIDE_SNAP_JSON:" + JSON.stringify(report));
}} finally {{
  while (tabs.length > 0) {{
    try {{ await closeTab(tabs[tabs.length - 1]); }} catch (_) {{ break; }}
  }}
}}
"""
            try:
                _, out_s, _ = run_proc([exe, "repl", "--json", "--file", "-"], stdin=js, timeout=90)
                text, err = parse_repl_json(out_s)
                m = re.search(r"ASIDE_SNAP_JSON:(\[.*\])", text)
                if m:
                    items = json.loads(m.group(1))
                    bad = 0
                    lines = []
                    for it in items:
                        png_path = out_dir / f"화면_{it['name']}.png"
                        raw_img = base64.b64decode(it["b64"])
                        try:
                            import io
                            from PIL import Image
                            with Image.open(io.BytesIO(raw_img)) as im:
                                im.save(png_path, format="PNG")
                        except Exception:
                            png_path.write_bytes(raw_img)
                        errs = list(it.get("errors") or [])
                        if it.get("brokenImgs"):
                            errs.append(f"깨진 이미지 {len(it['brokenImgs'])}개({', '.join(it['brokenImgs'][:3])})")
                        if it.get("textLen", 1) == 0:
                            errs.append("화면에 표시된 글자가 없음")
                        over = int(it.get("over") or 0)
                        if over > 0 or errs:
                            bad = 1
                        detail = f" ({' / '.join(errs)})" if errs else ""
                        lines.append(f"[Aside] {it['name']}({it['width']}x{it['height']}): 가로 넘침 {over}px, 오류 {len(errs)}건{detail} → {png_path.name}")
                    return bad, "\n".join(lines)
            except (OSError, subprocess.SubprocessError):
                pass

    # Aside 미실행/실패 시 로컬 파일이면 Playwright snap.js 폴백
    snap_js = pathlib.Path(__file__).with_name("snap.js")
    if fallback_node and file_path and shutil.which("node") and snap_js.is_file():
        r = subprocess.run(
            ["node", str(snap_js), str(file_path), str(out_dir)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, env=_env()
        )
        out = ((r.stdout or "") + "\n" + (r.stderr or "")).strip()
        if (out_dir / "화면_PC.png").is_file():
            return r.returncode, "[Playwright 폴백]\n" + out
    return 1, "Aside 브라우저(및 Playwright 폴백)로 화면을 촬영하지 못했습니다."


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor")

    p_mem = sp.add_parser("memory")
    p_mem.add_argument("query")
    p_mem.add_argument("--limit", type=int, default=5)

    p_res = sp.add_parser("research")
    p_res.add_argument("prompt")
    p_res.add_argument("--effort", default="medium", choices=("minimal", "low", "medium", "high", "ultrabrowse"))
    p_res.add_argument("--out", type=pathlib.Path)

    p_yt = sp.add_parser("youtube")
    p_yt.add_argument("query")
    p_yt.add_argument("--max-results", type=int, default=5)
    p_yt.add_argument("--details-top", type=int, default=2)
    p_yt.add_argument("--out", type=pathlib.Path)

    p_snap = sp.add_parser("snap")
    p_snap.add_argument("target")
    p_snap.add_argument("out_dir", type=pathlib.Path, nargs="?", default=pathlib.Path("AI회의실_결과"))

    a = ap.parse_args()
    if a.cmd == "doctor":
        info = doctor_info()
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if info["ok"] else 1
    if a.cmd == "memory":
        ok, txt = memory_search(a.query, a.limit)
        print(txt)
        return 0 if ok else 1
    if a.cmd == "research":
        ok, txt = web_research(a.prompt, a.effort)
        if ok and a.out:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if ok else 1
    if a.cmd == "youtube":
        ok, txt = youtube_research(a.query, a.max_results, a.details_top)
        if ok and a.out:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if ok else 1
    if a.cmd == "snap":
        rc, txt = snap(a.target, a.out_dir)
        print(txt)
        return rc
    return 1


if __name__ == "__main__":
    sys.exit(main())
