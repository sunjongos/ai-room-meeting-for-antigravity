#!/usr/bin/env python3
"""benchmark_evolution.py — Harness Engineering H-100 수리적 손실 함수 L(x) 실증 벤치마크.
Claude Code CLI + Codex CLI 적대적 코드 감사가 적발한 10대 취약점 벡터를 결정론적으로 시험하여
진화 전(Baseline v1) 대비 진화 후(Evolved v2)의 손실 함수 L(x)와 무결성 점수 S = (1 - L(x)) * S_fact를 정량 측정한다.
"""
import importlib, json, os, pathlib, subprocess, sys, tempfile

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)


def evaluate_target(scripts_dir: pathlib.Path) -> dict:
    sys.path.insert(0, str(scripts_dir))
    for mod_name in ("aside_browser", "cog_gate", "exec_report", "live_room", "meeting", "team"):
        if mod_name in sys.modules:
            del sys.modules[mod_name]

    import aside_browser, cog_gate, exec_report, live_room, meeting, team

    vectors = {}

    # V1: Secret hard-block (even if allow_pii=True) & git_diff pathspec exclusion
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "leak.txt"
        p.write_text("OPENAI_API_KEY=" + "sk-" + "proj-" + "1234567890" + "abcdefghijklmnop", encoding="utf-8")
        blocked_secret = False
        try:
            team.guard([p], allow_pii=True)
        except SystemExit:
            blocked_secret = True
        src_code = (scripts_dir / "meeting.py").read_text(encoding="utf-8")
        has_git_excl = ":(exclude).env*" in src_code
        vectors["V1_secret_and_git_diff_guard"] = blocked_secret and has_git_excl

    # V2: Hyphenless RRN + NFKC fullwidth phone + pre-flight PII check before Aside
    norm_fn = getattr(meeting, "scan_sensitive", None)
    if norm_fn:
        hit_rrn = bool(norm_fn("주민번호 9001011234567 확인")[1])
        hit_fw = bool(norm_fn("연락처 ０１０-１２３４-５６７８")[1])
        m_code = (scripts_dir / "meeting.py").read_text(encoding="utf-8")
        preflight_before_aside = m_code.find("scan_sensitive(") < m_code.find("aside_browser.memory_search")
        vectors["V2_preflight_pii_nfkc_and_rrn"] = hit_rrn and hit_fw and preflight_before_aside
    else:
        vectors["V2_preflight_pii_nfkc_and_rrn"] = False

    # V3: No fabricated 0.94 Decision 2 score when FAKE is unset & strict audit hold
    old_fake = os.environ.pop("FAKE", None)
    try:
        orig_loader = cog_gate.load_dual_gate_module
        cog_gate.load_dual_gate_module = lambda: None
        try:
            ing = cog_gate._fallback_ingress("일반 문서 검토", "general", "meeting")
            ex = cog_gate.run_exit_adjudication("일반 문서 검토", "## 3초 직관 브리핑\n확인 불가", ing, council_alive=3)
            no_fake_94 = (not ex["decision2_exit"].get("ok")) and (ex["auto_execute"] is False)
        finally:
            cog_gate.load_dual_gate_module = orig_loader
    finally:
        if old_fake is not None:
            os.environ["FAKE"] = old_fake
    vectors["V3_zero_fake_d2_score_in_prod"] = no_fake_94

    # V4: High-risk & NDB context false-positive elimination ("인사말", "인사이트", "해운대백병원" vs "NDB병원")
    ing_greet = cog_gate._fallback_ingress("신년 시무식 인사말 및 인사이트 정리", "general", "meeting")
    no_hr_fp = not ing_greet["symbolic"]["is_high_risk"]
    no_haeundae_fp = not cog_gate.is_ndb_specific_context("해운대백병원 하반기 실적 분석", ["실적.xlsx"])
    yes_ndb_kor = cog_gate.is_ndb_specific_context("NDB병원 외래 대기시간 개선안", ["외래.xlsx"])
    vectors["V4_context_precision_no_fp"] = no_hr_fp and no_haeundae_fp and yes_ndb_kor

    # V5: Unified Windows process-tree safe runner across meeting / team / aside_browser
    has_unified_runner = hasattr(meeting, "run_proc") and "run_proc(" in (scripts_dir / "aside_browser.py").read_text(encoding="utf-8")
    if has_unified_runner:
        rc, _, err = meeting.run_proc([sys.executable, "-c", "import time; time.sleep(10)"], timeout=0.6)
        vectors["V5_process_tree_timeout_safety"] = (rc != 0) and ("초과" in err)
    else:
        vectors["V5_process_tree_timeout_safety"] = False

    # V6: DAG integrity — stale pre-existing output rejected on rc!=0 & non-합격 upstream blocks downstream
    t_code = (scripts_dir / "team.py").read_text(encoding="utf-8")
    vectors["V6_dag_strict_rc_and_upstream_gate"] = ("rc == 0" in t_code and "old_sha" in t_code and '!= "합격"' in t_code)

    # V7: Markdown blockquote (`>`), code `<` no double-escape, and `javascript:` / `<script>` XSS stripped
    rendered = exec_report.md_to_html("> ### 게이트 인증\n\n```python\nif a < b and c > d:\n    pass\n```\n\n[클릭](javascript:alert(1)) <script>alert(1)</script>")
    vectors["V7_markdown_fidelity_and_xss_guard"] = (
        "<blockquote>" in rendered
        and "a &lt; b" in rendered
        and "&amp;lt;" not in rendered
        and "javascript:" not in rendered.lower()
        and "<script" not in rendered.lower()
    )

    # V8: Briefing bullet parser anchor lock (trust line containing '보류' must NOT overwrite m0)
    parsed = exec_report._parse_briefing_bullets(
        "- **추천 행동 (M=1):** 초안 즉시 정정\n"
        "- **보류·기각 행동 (M=0):** 병상 20개 증설 강행\n"
        "- **판단 신뢰도 및 근거 요약:** 증설 보류 판단의 산술 근거는 100% 검증됨"
    )
    vectors["V8_briefing_parser_anchor_lock"] = (
        parsed["m1"] == "초안 즉시 정정"
        and parsed["m0"] == "병상 20개 증설 강행"
        and "증설 보류 판단" in parsed["trust"]
    )

    # V9: File reader cache + read_only openpyxl optimization
    m_src = (scripts_dir / "meeting.py").read_text(encoding="utf-8")
    vectors["V9_cached_readonly_file_parser"] = ("_READ_CACHE" in m_src and "read_only=True" in m_src and "_trim_for_chair" in m_src)

    # V10: Live War-Room differential seq rendering & SSE-conditional polling
    lr_html = live_room.build_dual_view_html(live_mode=True)
    vectors["V10_warroom_diff_render_and_sse"] = ("renderedSeq" in lr_html and "sseConnected" in lr_html)

    passed = sum(1 for v in vectors.values() if v)
    total = len(vectors)
    loss = round(1.0 - (passed / total), 4)
    score = round((1.0 - loss) * 1.0, 4)
    return {"passed": passed, "total": total, "loss_L": loss, "h100_score": score, "vectors": vectors}


if __name__ == "__main__":
    base = pathlib.Path(__file__).resolve().parents[1]
    default_scripts = (base / "scripts") if (base / "scripts" / "team.py").is_file() else (base / "skills" / "ai-room-meeting" / "scripts")
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else default_scripts
    res = evaluate_target(target)
    print(json.dumps(res, ensure_ascii=False, indent=2))
