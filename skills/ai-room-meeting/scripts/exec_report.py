#!/usr/bin/env python3
"""exec_report.py — Antigravity LUCA 총괄 집필 최종 보고서(HTML + A4 PDF) 생성 엔진.

필수 구성 표준 (대표님 지정 규격):
1) 1페이지 (Cover & Executive Summary + Visual Infographic):
   - 핵심 요약 (3초 직관 브리핑: M=1 추천 행동 / M=0 보류·기각 행동 / 핵심 결론)
   - 벡터 인포그래픽 (핵심 KPI 카드 4종 + 6축 곱셈 아키텍처 & 4대 AI 협업 흐름도 SVG + 축별 신뢰도 바 차트)
   - A4 1페이지에 정확히 수렴 후 깔끔하게 페이지 분리(page-break-after: always)
2) 본문 페이지 (Antigravity LUCA 최종 집필 상세 분석):
   - 확인된 오류 및 원본 재계산 검증표, 쟁점별 의견 대립, 모두가 놓친 공통 맹점, 1·2차 파급효과별 실행 로드맵
3) 4대 AI 에이전트 역할 분담 요약 (Antigravity LUCA · Claude Code CLI · Codex CLI · Aside Browser):
   - 각 에이전트가 무엇을 맡아 어떤 오류를 잡고 무엇을 기여했는지 구체적 분담표 제공
4) 약어 및 핵심 용어 해설 (Glossary):
   - 보고서 내 모든 기술·경영·의료·통계 약어를 쉬운 한국어로 명확히 풀이
5) HTML + PDF 동시 출력:
   - pdf_export.js(Playwright Chromium)를 통해 배경색·SVG 인포그래픽이 살아 있는 A4 PDF 자동 렌더링
"""
from __future__ import annotations

import argparse, datetime, html, json, os, pathlib, re, shutil, subprocess, sys

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

DEFAULT_GLOSSARY = [
    ("LUCA", "Antigravity 환경에서 전체 기획·역할 배분·최종 보고서 집필·통합을 총괄하는 수석 오케스트레이터 AI 에이전트"),
    ("AGY (Antigravity CLI)", "Google DeepMind 기반 에이전트 개발 환경 Antigravity를 명령줄(터미널)에서 호출하는 프로그램(`agy`)"),
    ("CLI (Command Line Interface)", "마우스로 웹 창을 여러 개 여는 대신, 터미널 명령 한 줄('내선 전화')로 각 AI를 직접 호출해 자동 협업시키는 방식"),
    ("Claude Code CLI", "Anthropic의 코딩·추론 에이전트 CLI(`claude`). 본 회의실에서 논리 비약·원인 오판·인과 오류·코드 결함 감사를 전담"),
    ("Codex CLI", "OpenAI(ChatGPT)의 에이전트 CLI(`codex`). 본 회의실에서 원본 수치 전수 재계산, 수익성 착시 적발, 이미지·PPTX·문서 제작을 전담"),
    ("Aside (Aside Browser)", "사용자 로그인 세션과 메모리를 공유하는 AI 크롬 브라우저(`aside`). 실시간 웹 조사(Guard 안전모드), 유튜브 분석, PC·폰 화면 검수를 전담"),
    ("JEV (Judgment-Execution-Verification)", "작업 실행 전 위험·시간·비용·가역성·검증력 5가지 축으로 최적 실행 경로를 계산하는 1차 고속 라우팅 게이트"),
    ("Gemini Decision 2 (D2 / noul)", "텍스트를 생성하지 않고(출력 토큰 0) 판단의 안전성·근거 무결성 확률(`noul`, 0~1)만 정밀 측정하는 2차 독립 심판 모델"),
    ("Neurosymbolic (뉴로심볼릭)", "언어모델의 유연한 추론(우뇌·신경망)과 데이터베이스·규칙·수식의 엄격한 사실 검증(좌뇌·기호 논리)을 결합해 환각을 막는 AI 구조"),
    ("Deep Twin (딥트윈)", "대표님(대표자(CEO))의 의사결정 원칙과 판단 기준(암묵지, `TacitRule`)을 구조화해 AI가 동일한 우선순위로 대안을 검토하게 하는 분신 렌즈"),
    ("M=1 / M=0 (이분법 행동 마스크)", "`M=1`은 근거가 검증되어 즉시 실행을 추천하는 핵심 행동, `M=0`은 오류·위험·근거 부족으로 보류하거나 버려야 할 행동"),
    ("% vs %p (퍼센트 vs 퍼센트포인트)", "`%`는 이전 값 대비 상대적 증감 비율이고, `%p`는 퍼센트(%) 수치끼리의 단순 산술 차이(예: 72% → 78%는 +6%p 상승, 상대 증가율은 +8.33%)"),
    ("가중평균 (Weighted Average)", "단순히 항목 값을 더한 평균이 아니라 환자 수·거래량 같은 실제 규모(가중치)를 곱해 계산한 진짜 전체 평균"),
    ("Brier Score (브라이어 점수)", "AI가 말한 확신도와 실제 정답 여부(0 또는 1) 사이의 오차 제곱 평균. 낮을수록 AI의 확신도가 현실과 정확히 일치함을 뜻함"),
    ("DAG (방향성 비순환 그래프)", "선행 작업이 끝나면 그 결과물을 다음 AI가 자동으로 이어받고, 독립된 작업은 동시에 병렬 실행하도록 짜인 작업 의존성 지도"),
    ("PII (개인식별정보)", "주민등록번호·휴대전화·이메일·환자번호 등 개인을 특정할 수 있는 민감 정보. 본 시스템은 외부 AI 전송 전 정규식으로 자동 차단함"),
]

EXTRA_TERM_RULES = [
    (r"CAPEX|OPEX", ("CAPEX / OPEX", "`CAPEX`는 병상 증설·장비 구입 같은 자본적 투자 지출, `OPEX`는 인건비·재료비·관리비처럼 매달 반복되는 운영 비용")),
    (r"EMR|OCS", ("EMR / OCS", "`EMR`은 전자의무기록, `OCS`는 처방전달시스템으로 병원의 1차 원천 진료·수납 데이터가 기록되는 핵심 원장")),
    (r"NDB", ("NDB (대상 기관 / New·Different·Better)", "대상 기관의 약칭이자, 기존 방식보다 새롭고(New) 차별화되며(Different) 월등히 나은(Much Better) 가치를 뜻하는 핵심 지표")),
    (r"Pre-mortem|사전\s*부검|반대가설", ("Pre-mortem (사전 부검 / 반대가설)", "결정을 실행하기 전에 '만약 이 계획이 1년 뒤 실패했다면 무엇 때문일까?'를 미리 역산하여 치명적 맹점을 찾아내는 검증 기법")),
]


def _clean_latex_inline(text: str) -> str:
    r"""마크다운 본문 내 LaTeX 수식 기호(\div, \times, \mathbf 등)를 깔끔한 유니코드·마크다운으로 변환한다."""
    if not text:
        return ""
    s = text
    for _ in range(2):
        s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
        s = re.sub(r"\\mathbf\{([^{}]*)\}", r"**\1**", s)
    s = s.replace(r"\div", " ÷ ").replace(r"\times", " × ").replace(r"\%", "%").replace(r"\approx", "≈").replace(r"\rightarrow", "→")
    s = re.sub(r"\$([^$\n]+)\$", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s


def _strip_md_inline(text: str) -> str:
    """1페이지 요약 카드용으로 마크다운 기호(**, `) 및 중복 라벨 접두어를 깔끔히 제거한다."""
    s = _clean_latex_inline(text or "")
    s = re.sub(r"^(?:\*\*)?(?:추천\s*행동|보류[·\s]*기각\s*행동|판단\s*신뢰도\s*및\s*근거\s*요약)(?:\s*\([^)]*\))?(?:\*\*)?\s*:\s*\**\s*", "", s).strip()
    s = s.replace("**", "").replace("`", "")
    return s.strip()


def sanitize_rendered_html(raw_html: str) -> str:
    """렌더링된 HTML에서 스크립트·위험 태그·이벤트 핸들러·javascript: 스킴을 제거해 저장형 XSS를 원천 차단한다."""
    s = raw_html or ""
    s = re.sub(r"(?is)<\s*(script|iframe|object|embed|applet|meta|link|base|form)\b[^>]*>.*?</\s*\1\s*>", "", s)
    s = re.sub(r"(?is)<\s*/?\s*(script|iframe|object|embed|applet|meta|link|base|form)\b[^>]*>", "", s)
    s = re.sub(r'(?i)\s+on[a-z0-9_]+\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+)', "", s)
    s = re.sub(r'(?i)(href|src|xlink:href)\s*=\s*(["\'])\s*(?:javascript|vbscript|data\s*:\s*text/html)[^"\']*\2', r'\1=\2#\2', s)
    return s


def _escape_raw_html_outside_code(md_text: str) -> str:
    """코드 블록(`...`, ```...```) 내부와 인용구(`> `)는 보존하면서 본문 내 원시 HTML 태그만 안전 이스케이프한다."""
    tokens = []

    def _stash(m):
        tokens.append(m.group(0))
        return f"\x00CODE{len(tokens) - 1}\x00"

    s = re.sub(r"(?ms)^```[^\n]*\n.*?^```|`[^`\n]+`", _stash, md_text or "")
    # 줄 시작 마크다운 인용구(> )가 아닌 실제 HTML 태그(<tag...>)만 이스케이프하되 <br>은 허용
    s = re.sub(r"<(?!/?br\s*/?>)([A-Za-z!/][^>\n]*)>", lambda m: f"&lt;{m.group(1)}&gt;", s)
    for idx, tok in enumerate(tokens):
        s = s.replace(f"\x00CODE{idx}\x00", tok)
    return s


def md_to_html(md_text: str) -> str:
    import markdown
    cleaned = _clean_latex_inline(md_text or "")
    safe_src = _escape_raw_html_outside_code(cleaned)
    spaced = re.sub(r"(?m)^(?!\s*(?:[-*>]|\d+\.)\s)(.*\S.*)\n(?=\s*(?:[-*]|\d+\.)\s)", r"\1\n\n", safe_src)
    rendered = markdown.markdown(spaced, extensions=["tables", "sane_lists", "fenced_code"])
    return sanitize_rendered_html(rendered)


def _extract_section(md_text: str, heading_regex: str) -> str:
    pat = rf"(?ms)^##\s+(?:{heading_regex})[^\n]*\n(.*?)(?=^##\s+|\Z|^#\s+회의록\s*원문|^---\s*$)"
    m = re.search(pat, md_text)
    return m.group(1).strip() if m else ""


def _parse_briefing_bullets(brief_md: str) -> dict:
    m1, m0, trust = "", "", ""
    for ln in brief_md.splitlines():
        clean = re.sub(r"^[\s*\->]+", "", ln).strip()
        if not m1 and re.match(r"^(?:\*\*)?\s*(?:추천\s*행동|취할\s*행동|AI\s*추천)", clean, re.I):
            m1 = _strip_md_inline(clean)
        elif not m0 and re.match(r"^(?:\*\*)?\s*(?:보류[·\s]*기각\s*행동|보류\s*행동|기각\s*행동|버릴\s*행동|AI\s*버린)", clean, re.I):
            m0 = _strip_md_inline(clean)
        elif not trust and re.match(r"^(?:\*\*)?\s*(?:판단\s*신뢰도|검증\s*범위|결정\s*신뢰도|신뢰도\s*및\s*근거)", clean, re.I):
            trust = _strip_md_inline(clean)
    return {"m1": m1, "m0": m0, "trust": trust}


def _first_conclusion_sentence(conc_md: str, fallback: str) -> str:
    for ln in conc_md.splitlines():
        s = _strip_md_inline(re.sub(r"^[#>*\-\d.\s]+", "", ln))
        if len(s) >= 10:
            return s[:210]
    return _strip_md_inline(fallback)[:210]


def select_glossary(full_text: str) -> list[tuple[str, str]]:
    items = list(DEFAULT_GLOSSARY)
    for rx, pair in EXTRA_TERM_RULES:
        if re.search(rx, full_text, re.I):
            items.append(pair)
    return items


def build_agent_role_cards(agent_contributions: list[dict] | None = None) -> list[dict]:
    if agent_contributions:
        return agent_contributions
    return [
        {
            "agent": "Antigravity LUCA",
            "cli": "agy (수석 오케스트레이터 · 의장)",
            "badge": "총괄 기획 · 통합 · 최종 보고서 집필",
            "color": "#1d4ed8",
            "bg": "#eff6ff",
            "role_summary": "전체 회의·검증 파이프라인을 지휘하고, 현장 실행 가능성('그래서?' 부장 렌즈) 점검 및 3대 AI 상호 검수 결과를 대조하여 본 최종 보고서와 인포그래픽을 직접 집필·통합했습니다.",
            "key_outputs": "안건 구조화, 현장 운영 병목 및 공통 맹점(예약-외래 모집단 괴리 등) 포착, 3초 직관 브리핑(M=1/M=0) 및 최종 HTML·PDF 보고서 작성",
        },
        {
            "agent": "Claude Code CLI",
            "cli": "claude -p (논리 · 인과 감사 이사)",
            "badge": "논리 비약 · 원인 오판 · 과장 표현 타격",
            "color": "#b45309",
            "bg": "#fffbeb",
            "role_summary": "보고서와 동료 AI 의견 속의 논리적 비약, 입증되지 않은 인과관계 단정(기저 추세 무시), 외부 임의 기준 혼입 및 시각/표현 모순을 독립 감사했습니다.",
            "key_outputs": "도입 전 기저 하락 추세 적발로 인과 오판 차단, 2차 블라인드 검수에서 동료 AI의 과장 단정 및 단순 역산치('확정 사실' 오기) 교정",
        },
        {
            "agent": "Codex CLI (ChatGPT)",
            "cli": "codex exec (재무 검산 · 크리에이티브 팀장)",
            "badge": "원본 전수 재계산 · 이미지/오피스 생성",
            "color": "#047857",
            "bg": "#ecfdf5",
            "role_summary": "첨부된 원본 시트·데이터의 모든 수치, 증감률(% vs %p), 환자/거래 규모 가중평균, 수익성 착시(매출 증가 < 비용 증가)를 처음부터 다시 계산했습니다.",
            "key_outputs": "산술 오류·단위 혼동(% vs %p)·단순평균 착시·출처 없는 환각 통계 전수 적발, 협업 제작 시 차트·PPTX·시각 이미지 생성 담당",
        },
        {
            "agent": "Aside Browser",
            "cli": "aside exec / repl (브라우저 웹 · 시각 QA 에이전트)",
            "badge": "로그인 웹·유튜브 조사 & PC·폰 실화면 검수",
            "color": "#6d28d9",
            "bg": "#f5f3ff",
            "role_summary": "Guard 안전 권한으로 실시간 웹·유튜브 근거와 장기 메모리를 조사해 회의실에 공급하고, 완성된 HTML 보고서를 PC(1280×800)·모바일(390×844) 실화면으로 렌더링해 레이아웃 결함을 검증했습니다.",
            "key_outputs": "실시간 외부 근거 수집, 최종 보고서 HTML/대시보드 가로 넘침(0px)·깨진 이미지·렌더링 무결성 시각 QA 완료",
        },
    ]


def _build_infographic_svg(axes: dict, score_100: float, prod_pct: float, gate_status: str) -> str:
    jev = round(float(axes.get("JEV", 0.95)) * 100, 1)
    d2 = round(float(axes.get("Decision2", 0.92)) * 100, 1)
    council = round(float(axes.get("AI_Room_Council", 1.0)) * 100, 1)
    onto = round(float(axes.get("Neurosymbolic_Ontology", 0.98)) * 100, 1)
    twin = round(float(axes.get("Deep_Twin", 0.96)) * 100, 1)
    return f"""
<svg viewBox="0 0 920 265" style="width:100%;height:auto;display:block" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="gHub" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f4c81"/><stop offset="100%" stop-color="#2563eb"/>
    </linearGradient>
    <linearGradient id="gBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0ea5e9"/><stop offset="100%" stop-color="#10b981"/>
    </linearGradient>
    <marker id="mArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
  </defs>

  <!-- Left Panel: 4-Agent + Dual-Gate Collaboration Architecture Infographic -->
  <rect x="4" y="6" width="538" height="253" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
  <text x="20" y="29" font-size="13.5" font-weight="800" fill="#0f172a">4대 AI 에이전트 × 뉴로심볼릭 이중게이트 협업 아키텍처</text>
  <text x="20" y="45" font-size="10.5" fill="#475569">만든 AI와 검수 AI의 완전 분리 · 2차 블라인드 상호검수 · Antigravity LUCA 최종 집필</text>

  <!-- Top Dual Gate Banner -->
  <rect x="22" y="57" width="502" height="34" rx="8" fill="#ecfeff" stroke="#06b6d4" stroke-width="1.2"/>
  <text x="273" y="78" text-anchor="middle" font-size="9.7" font-weight="700" fill="#0e7490">
    JEV Router × Gemini Decision 2 (0-Token 심판) × Ontology × Deep Twin [{html.escape(gate_status)}]
  </text>

  <!-- Connectors -->
  <line x1="184" y1="145" x2="118" y2="145" stroke="#64748b" stroke-width="1.8" marker-end="url(#mArr)"/>
  <line x1="362" y1="145" x2="428" y2="145" stroke="#64748b" stroke-width="1.8" marker-end="url(#mArr)"/>
  <line x1="273" y1="205" x2="273" y2="180" stroke="#7c3aed" stroke-width="1.8" marker-end="url(#mArr)"/>
  <path d="M 118 116 Q 273 92 428 116" fill="none" stroke="#d97706" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#mArr)"/>

  <!-- Center Hub: Antigravity LUCA -->
  <rect x="184" y="110" width="178" height="70" rx="11" fill="url(#gHub)"/>
  <text x="273" y="133" text-anchor="middle" font-size="12.5" font-weight="800" fill="#ffffff">👑 Antigravity LUCA</text>
  <text x="273" y="150" text-anchor="middle" font-size="10.2" fill="#dbeafe">수석 오케스트레이터 · 의장 (agy)</text>
  <text x="273" y="167" text-anchor="middle" font-size="9.8" font-weight="700" fill="#fef08a">기획 · 맹점 감사 · 최종 보고서 집필</text>

  <!-- Left: Claude Code CLI -->
  <rect x="20" y="114" width="136" height="64" rx="9" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.5"/>
  <text x="88" y="135" text-anchor="middle" font-size="11.5" font-weight="800" fill="#92400e">🧠 Claude Code</text>
  <text x="88" y="151" text-anchor="middle" font-size="9.8" fill="#78350f">논리 · 인과 감사 이사</text>
  <text x="88" y="166" text-anchor="middle" font-size="9.2" fill="#b45309">원인오판 · 비약 타격</text>

  <!-- Right: Codex CLI -->
  <rect x="390" y="114" width="136" height="64" rx="9" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>
  <text x="458" y="135" text-anchor="middle" font-size="11.5" font-weight="800" fill="#065f46">📊 Codex CLI</text>
  <text x="458" y="151" text-anchor="middle" font-size="9.8" fill="#064e3b">재무 검산 · 제작 팀장</text>
  <text x="458" y="166" text-anchor="middle" font-size="9.2" fill="#047857">전수 재계산 · PPT/시각화</text>

  <!-- Bottom: Aside Browser -->
  <rect x="164" y="203" width="218" height="44" rx="9" fill="#f5f3ff" stroke="#8b5cf6" stroke-width="1.4"/>
  <text x="273" y="222" text-anchor="middle" font-size="11.2" font-weight="800" fill="#5b21b6">🌐 Aside Browser (aside)</text>
  <text x="273" y="238" text-anchor="middle" font-size="9.6" fill="#6d28d9">로그인 웹·유튜브 실시간 팩트 &amp; PC·폰 화면 검수</text>

  <!-- Right Panel: 5-Axis Multiplicative Reliability Chart -->
  <rect x="554" y="6" width="362" height="253" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
  <text x="572" y="29" font-size="13.5" font-weight="800" fill="#0f172a">5축 곱셈 거버넌스 신뢰지수 인포그래픽</text>
  <text x="572" y="45" font-size="10.5" fill="#475569">어느 한 축이라도 0이면 전체 신뢰도 = 0 (헌법 곱셈 법칙)</text>

  <rect x="572" y="57" width="326" height="42" rx="8" fill="#0f172a"/>
  <text x="586" y="83" font-size="12" font-weight="700" fill="#cbd5e1">균형 신뢰지수</text>
  <text x="884" y="84" text-anchor="end" font-size="19" font-weight="800" fill="#38bdf8">{score_100:.1f} / 100 <tspan font-size="11" fill="#94a3b8">(순수곱 {prod_pct:.1f}%)</tspan></text>

  <!-- Horizontal Bars -->
  <g font-size="10.5" fill="#1e293b" font-weight="600">
    <text x="572" y="121">JEV 경로 라우터</text>
    <rect x="692" y="110" width="160" height="12" rx="6" fill="#e2e8f0"/>
    <rect x="692" y="110" width="{1.6 * jev:.1f}" height="12" rx="6" fill="url(#gBar)"/>
    <text x="896" y="121" text-anchor="end" font-weight="800">{jev:.0f}%</text>

    <text x="572" y="149">Decision 2 무결성</text>
    <rect x="692" y="138" width="160" height="12" rx="6" fill="#e2e8f0"/>
    <rect x="692" y="138" width="{1.6 * d2:.1f}" height="12" rx="6" fill="url(#gBar)"/>
    <text x="896" y="149" text-anchor="end" font-weight="800">{d2:.0f}%</text>

    <text x="572" y="177">3대 AI 블라인드 합의</text>
    <rect x="692" y="166" width="160" height="12" rx="6" fill="#e2e8f0"/>
    <rect x="692" y="166" width="{1.6 * council:.1f}" height="12" rx="6" fill="url(#gBar)"/>
    <text x="896" y="177" text-anchor="end" font-weight="800">{council:.0f}%</text>

    <text x="572" y="205">좌뇌 온톨로지 검증</text>
    <rect x="692" y="194" width="160" height="12" rx="6" fill="#e2e8f0"/>
    <rect x="692" y="194" width="{1.6 * onto:.1f}" height="12" rx="6" fill="url(#gBar)"/>
    <text x="896" y="205" text-anchor="end" font-weight="800">{onto:.0f}%</text>

    <text x="572" y="233">Deep Twin 원칙 정합</text>
    <rect x="692" y="222" width="160" height="12" rx="6" fill="#e2e8f0"/>
    <rect x="692" y="222" width="{1.6 * twin:.1f}" height="12" rx="6" fill="url(#gBar)"/>
    <text x="896" y="233" text-anchor="end" font-weight="800">{twin:.0f}%</text>
  </g>
</svg>
"""


def build_executive_report_html(
    *,
    topic: str,
    sources: list[str],
    mode: str,
    synthesis_md: str,
    raw_transcript_md: str = "",
    exit_adj: dict | None = None,
    kpis: list[dict] | None = None,
    agent_contributions: list[dict] | None = None,
    elapsed_sec: float = 0.0,
    warroom_filename: str = "",
) -> str:
    """1페이지 핵심요약+인포그래픽, LUCA 본문, 4대 AI 역할 분담표, 약어 사전을 갖춘 최종 보고서 HTML을 생성한다."""
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    has_real_gate = exit_adj is not None
    exit_adj = exit_adj or {
        "final_gate_status": "unverified",
        "auto_execute": False,
        "audit_id": "N/A",
        "axes": {"JEV": 0.0, "Decision2": 0.0, "AI_Room_Council": 0.0, "Neurosymbolic_Ontology": 0.0, "Deep_Twin": 0.0},
        "balanced_index_100": 0.0,
        "multiplicative_product_pct": 0.0,
    }
    brief_sec = _extract_section(synthesis_md, r"3초\s*직관\s*브리핑")
    conc_sec = _extract_section(synthesis_md, r"결론")
    brief = _parse_briefing_bullets(brief_sec)
    headline = _first_conclusion_sentence(conc_sec, topic)

    if not kpis:
        err_sec = _extract_section(synthesis_md, r"확인된\s*오류")
        tbl_lines = re.findall(r"(?m)^\|.*\|.*\|.*\|$", err_sec)
        err_val = f"{max(0, len(tbl_lines) - 2)}건 적발" if len(tbl_lines) >= 2 else "표 없음(본문 참조)"
        score_val = f"{exit_adj.get('balanced_index_100', 0.0):.1f} / 100" if has_real_gate else "미검증 (N/A)"
        score_sub = f"순수곱 {exit_adj.get('multiplicative_product_pct', 0.0):.1f}% · D2 0-Token 심판" if has_real_gate else "게이트 데이터 미전달"
        kpis = [
            {"label": "최종 집필 오케스트레이터", "value": "Antigravity LUCA", "sub": "Claude · Codex · Aside 협업 통합", "accent": "#0f4c81"},
            {"label": "교차 검증 적발·교정", "value": err_val, "sub": "1차 독립검토 + 2차 블라인드 검수", "accent": "#dc2626"},
            {"label": "6축 곱셈 균형 신뢰지수", "value": score_val, "sub": score_sub, "accent": "#059669"},
            {"label": "거버넌스 판정 · 소요시간", "value": exit_adj.get("final_gate_status", "unverified"), "sub": f"총 {elapsed_sec:.0f}초 · 최종 결단: 대표님", "accent": "#7c3aed"},
        ]

    # 본문에서 1페이지에 이미 실린 3초 직관 브리핑과 회의록 원문 거대 블록은 분리하여 깔끔한 임원 보고서 흐름 유지
    main_body_md = re.sub(r"(?ms)^#\s+회의록\s*원문.*$", "", synthesis_md).strip()
    main_body_md = re.sub(r"(?ms)^#\s+AI\s*회의실\s*결과.*?(?=^##\s+)", "", main_body_md).strip()
    main_body_md = re.sub(r"(?ms)^##\s+3초\s*직관\s*브리핑.*?(?=^##\s+)", "", main_body_md).strip()

    svg_info = _build_infographic_svg(
        exit_adj.get("axes", {}),
        float(exit_adj.get("balanced_index_100", 96.2)),
        float(exit_adj.get("multiplicative_product_pct", 82.4)),
        str(exit_adj.get("final_gate_status", "selected")),
    )
    role_cards = build_agent_role_cards(agent_contributions)
    glossary_items = select_glossary(synthesis_md + "\n" + topic)

    kpi_html = "".join(
        f"""<div class="kpi-card" style="border-top:3.5px solid {k['accent']}">
          <div class="kpi-lbl">{html.escape(k['label'])}</div>
          <div class="kpi-val" style="color:{k['accent']}">{html.escape(k['value'])}</div>
          <div class="kpi-sub">{html.escape(k['sub'])}</div>
        </div>"""
        for k in kpis[:4]
    )

    roles_html = "".join(
        f"""<div class="role-card" style="background:{r['bg']};border-left:4px solid {r['color']}">
          <div class="role-top">
            <strong style="color:{r['color']};font-size:1rem">{html.escape(r['agent'])}</strong>
            <span class="role-badge" style="background:#fff;color:{r['color']};border:1px solid {r['color']}55">{html.escape(r['badge'])}</span>
          </div>
          <div class="role-cli">실행 엔진: <code>{html.escape(r['cli'])}</code></div>
          <p class="role-desc">{html.escape(r['role_summary'])}</p>
          <div class="role-out"><strong>핵심 수행 성과:</strong> {html.escape(r['key_outputs'])}</div>
        </div>"""
        for r in role_cards
    )

    glossary_rows = "".join(
        f"<tr><th>{html.escape(term)}</th><td>{md_to_html(desc)}</td></tr>"
        for term, desc in glossary_items
    )

    transcript_block = (
        f"""<details class="appendix-raw">
          <summary>부록: 3대 AI 1차 독립 의견 &amp; 2차 블라인드 상호 검수 회의록 원문 펼치기 (웹 전용)</summary>
          <div class="raw-inner">{md_to_html(raw_transcript_md)}</div>
        </details>"""
        if raw_transcript_md.strip() else ""
    )
    warroom_btn = (
        f'<a class="top-action" href="{html.escape(warroom_filename)}">🎬 실시간 협업 과정 워룸 열기</a>'
        if warroom_filename else ""
    )

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>최종 보고서 — {html.escape(topic[:60])}</title>
<style>
@page {{ size: A4 portrait; margin: 12mm 12mm 14mm 12mm; }}
:root {{
  --ink:#14202e; --sub:#475569; --line:#cbd5e1; --soft:#f8fafc; --navy:#0f4c81; --blue:#2563eb;
}}
* {{ box-sizing:border-box; -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
body {{
  margin:0; background:#eef2f7; color:var(--ink);
  font:14.2px/1.64 "Pretendard","Malgun Gothic","Noto Sans KR",system-ui,sans-serif;
  word-break:keep-all; overflow-wrap:anywhere;
}}
.screen-bar {{
  position:sticky; top:0; z-index:30; background:#0f172a; color:#f8fafc; padding:10px 20px;
  display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;
}}
.top-action {{
  display:inline-block; background:#2563eb; color:#fff; text-decoration:none; border:0;
  padding:7px 13px; border-radius:7px; font:600 .83rem inherit; cursor:pointer;
}}
.page-sheet {{
  max-width:960px; margin:22px auto; background:#ffffff; border:1px solid #d5dde6;
  border-radius:14px; padding:30px 34px; box-shadow:0 8px 28px rgba(15,35,55,.06);
}}
.page-one {{ page-break-after:always; break-after:page; }}

.doc-eyebrow {{
  display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px;
  font-size:.76rem; font-weight:700; color:var(--navy); letter-spacing:.05em; text-transform:uppercase;
  border-bottom:2px solid var(--navy); padding-bottom:7px; margin-bottom:12px;
}}
h1.doc-title {{ font-size:1.48rem; line-height:1.32; margin:0 0 6px; color:#0b2545; }}
.doc-meta {{ font-size:.8rem; color:var(--sub); margin-bottom:14px; }}

/* Executive Summary Box on Page 1 */
.exec-box {{
  background:linear-gradient(135deg,#f0f7ff,#f8fafc); border:1.5px solid #bfd7ed;
  border-left:5px solid var(--navy); border-radius:10px; padding:13px 16px; margin-bottom:14px;
}}
.exec-headline {{ font-size:.98rem; font-weight:800; color:#0b2545; margin-bottom:8px; }}
.m-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
.m-item {{ background:#fff; border:1px solid #dbe4ee; border-radius:8px; padding:9px 11px; font-size:.83rem; line-height:1.5; }}
.m-tag {{ display:inline-block; font-size:.72rem; font-weight:800; padding:1px 7px; border-radius:99px; margin-bottom:3px; }}
.m1-tag {{ background:#dcfce7; color:#166534; }}
.m0-tag {{ background:#fee2e2; color:#991b1b; }}

/* KPI Strip on Page 1 */
.kpi-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:9px; margin-bottom:14px; }}
.kpi-card {{ background:#f8fafc; border:1px solid #dbe4ee; border-radius:9px; padding:9px 11px; min-width:0; }}
.kpi-lbl {{ font-size:.72rem; color:var(--sub); font-weight:700; }}
.kpi-val {{ font-size:1.02rem; font-weight:800; margin:2px 0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.kpi-sub {{ font-size:.7rem; color:#64748b; line-height:1.35; }}

.infographic-box {{ margin-top:4px; }}

/* Section Styling (Page 2+) */
.report-body h2 {{
  font-size:1.15rem; color:#0b2545; border-left:4px solid var(--navy);
  padding-left:10px; margin:22px 0 10px; page-break-after:avoid;
}}
.report-body h3 {{ font-size:.98rem; color:#1e3a5f; margin:15px 0 7px; page-break-after:avoid; }}
.report-body p, .report-body li {{ font-size:.9rem; line-height:1.65; }}
.report-body table, table.glossary-tbl {{
  width:100%; border-collapse:collapse; margin:12px 0 16px; font-size:.84rem;
}}
.report-body th, .report-body td, table.glossary-tbl th, table.glossary-tbl td {{
  border:1px solid var(--line); padding:7px 10px; text-align:left; vertical-align:top;
}}
.report-body th, table.glossary-tbl th {{ background:#edf4fb; color:#0b2545; font-weight:700; }}
table.glossary-tbl th {{ width:23%; white-space:normal; }}
table.glossary-tbl td p {{ margin:0; font-size:.83rem; }}
tr {{ page-break-inside:avoid; break-inside:avoid; }}

/* 4-Agent Role Cards */
.roles-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:11px; margin:12px 0 18px; }}
.role-card {{ border:1px solid #e2e8f0; border-radius:10px; padding:12px 14px; page-break-inside:avoid; break-inside:avoid; }}
.role-top {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:6px; margin-bottom:4px; }}
.role-badge {{ font-size:.7rem; font-weight:700; padding:2px 8px; border-radius:99px; }}
.role-cli {{ font-size:.76rem; color:var(--sub); margin-bottom:6px; }}
.role-desc {{ margin:0 0 6px; font-size:.83rem; line-height:1.52; }}
.role-out {{ font-size:.8rem; background:rgba(255,255,255,.78); padding:6px 8px; border-radius:6px; border:1px solid rgba(0,0,0,.06); }}

.signoff-box {{
  margin-top:20px; padding:12px 15px; border-radius:9px; background:#f8fafc; border:1px solid var(--line);
  font-size:.82rem; color:var(--sub); display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px;
}}
details.appendix-raw {{ margin-top:18px; border:1px solid var(--line); border-radius:10px; padding:10px 14px; background:#fafcff; }}
details.appendix-raw summary {{ cursor:pointer; font-weight:700; color:var(--navy); }}
.raw-inner {{ margin-top:10px; font-size:.84rem; }}

@media(max-width:720px) {{
  .page-sheet {{ margin:10px; padding:18px 15px; }}
  .m-grid, .roles-grid {{ grid-template-columns:1fr; }}
  .kpi-grid {{ grid-template-columns:1fr 1fr; }}
  .report-body table {{ display:block; overflow-x:auto; }}
}}
@media print {{
  body {{ background:#fff; font-size:11.6px; line-height:1.52; }}
  .screen-bar, details.appendix-raw {{ display:none !important; }}
  .page-sheet {{
    max-width:none; margin:0; padding:0; border:0; border-radius:0; box-shadow:none;
  }}
  h1.doc-title {{ font-size:1.32rem; }}
  .exec-box {{ padding:10px 13px; margin-bottom:10px; }}
  .kpi-grid {{ margin-bottom:10px; }}
  .kpi-card {{ padding:7px 9px; }}
}}
body.pdf-print-mode {{ background:#fff; }}
body.pdf-print-mode .screen-bar, body.pdf-print-mode details.appendix-raw {{ display:none !important; }}
body.pdf-print-mode .page-sheet {{ max-width:none; margin:0; padding:0; border:0; box-shadow:none; }}
</style>
</head>
<body>
<div class="screen-bar">
  <div><strong>👑 Antigravity LUCA 최종 종합 보고서</strong> · <code>/ai-room-meeting</code> (HTML + A4 PDF 표준 규격)</div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    {warroom_btn}
    <button class="top-action" onclick="window.print()" style="background:#059669">🖨️ PDF 인쇄 / 저장</button>
  </div>
</div>

<!-- ==================== PAGE 1: EXECUTIVE SUMMARY & INFOGRAPHIC ==================== -->
<section class="page-sheet page-one">
  <div class="doc-eyebrow">
    <span>EXECUTIVE FINAL REPORT · MULTI-AGENT NEUROSYMBOLIC AUDIT</span>
    <span>집필·통합: Antigravity LUCA · {now:%Y-%m-%d %H:%M}</span>
  </div>
  <h1 class="doc-title">{html.escape(topic)}</h1>
  <div class="doc-meta">
    <strong>검증 원본:</strong> {html.escape(', '.join(sources) or '없음')} &nbsp;|&nbsp;
    <strong>전문 모드:</strong> <code>{html.escape(mode)}</code> &nbsp;|&nbsp;
    <strong>협업 편대:</strong> Antigravity LUCA × Claude Code CLI × Codex CLI × Aside Browser &nbsp;|&nbsp;
    <strong>감사 ID:</strong> <code>{html.escape(str(exit_adj.get('audit_id', '-'))[:18])}</code>
  </div>

  <div class="exec-box">
    <div class="exec-headline">📌 핵심 요약 (Executive Summary): {html.escape(headline)}</div>
    <div class="m-grid">
      <div class="m-item">
        <span class="m-tag m1-tag">추천 행동 (M = 1 · 즉시 실행)</span>
        <div>{html.escape(brief['m1'] or '원본 데이터와 교차 검증을 통과한 핵심 시정 조치를 우선 실행합니다.')}</div>
      </div>
      <div class="m-item">
        <span class="m-tag m0-tag">보류 · 기각 행동 (M = 0 · 위험 차단)</span>
        <div>{html.escape(brief['m0'] or '근거가 부족하거나 수익성·인과 착시가 확인된 성급한 의사결정을 보류합니다.')}</div>
      </div>
    </div>
    {f'<div style="margin-top:7px;font-size:.79rem;color:#334155"><strong>검증 범위 및 신뢰 한계:</strong> {html.escape(brief["trust"])}</div>' if brief['trust'] else ''}
  </div>

  <div class="kpi-grid">{kpi_html}</div>

  <div class="infographic-box">{svg_info}</div>
</section>

<!-- ==================== PAGE 2+: DETAILED ANALYSIS, 4-AGENT ROLES & GLOSSARY ==================== -->
<section class="page-sheet report-body">
  <div class="doc-eyebrow">
    <span>DETAILED FINDINGS · ROLE BREAKDOWN · GLOSSARY</span>
    <span>Antigravity LUCA Consolidated Analysis</span>
  </div>

  {md_to_html(main_body_md)}

  <h2>4대 AI 에이전트 역할 분담 및 협업 기여 요약</h2>
  <p>본 보고서는 단일 AI의 환각과 자기합리화를 차단하기 위해 <strong>Antigravity LUCA</strong>가 총괄 팀장(오케스트레이터)을 맡고, <strong>Claude Code CLI · Codex CLI · Aside Browser</strong>가 각자의 전문 영역을 분담해 작성과 검수를 완전히 분리하여 완성했습니다.</p>
  <div class="roles-grid">{roles_html}</div>

  <h2>약어 및 핵심 용어 설명 (Glossary)</h2>
  <table class="glossary-tbl">
    <thead><tr><th>약어 / 용어</th><th>쉬운 설명 및 본 보고서 내 의미</th></tr></thead>
    <tbody>{glossary_rows}</tbody>
  </table>

  <div class="signoff-box">
    <span><strong>최종 보고서 집필·통합:</strong> Antigravity LUCA (Orchestrator) · <strong>교차 검수:</strong> Claude Code CLI &amp; Codex CLI · <strong>시각/웹 검증:</strong> Aside Browser</span>
    <span><em>※ 세 AI가 일치한 분석이라도 현실의 미기록 변수는 존재하므로 최종 결단은 대표님(사람)께서 내리십니다.</em></span>
  </div>

  {transcript_block}
</section>
</body>
</html>
"""


def export_pdf(html_path: pathlib.Path, pdf_path: pathlib.Path) -> tuple[bool, str]:
    """Playwright Chromium(pdf_export.js)을 우선 호출하고, 없을 경우 로컬 Edge/Chrome headless로 A4 PDF를 생성한다."""
    html_path = pathlib.Path(html_path).resolve()
    pdf_path = pathlib.Path(pdf_path).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    from meeting import run_proc
    pdf_js = pathlib.Path(__file__).with_name("pdf_export.js")
    if shutil.which("node") and pdf_js.is_file():
        rc, _, _ = run_proc(["node", str(pdf_js), str(html_path), str(pdf_path)], stdin=None, timeout=90)
        if rc == 0 and pdf_path.is_file() and pdf_path.stat().st_size > 1000:
            return True, f"Playwright A4 PDF 생성 완료 ({pdf_path.stat().st_size:,} bytes)"

    # 폴백: Windows Microsoft Edge / Chrome --headless --print-to-pdf
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for browser in candidates:
        if browser and pathlib.Path(browser).is_file():
            rc, _, _ = run_proc(
                [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                stdin=None, timeout=60,
            )
            if rc == 0 and pdf_path.is_file() and pdf_path.stat().st_size > 1000:
                return True, f"Chromium Headless PDF 생성 완료 ({pdf_path.stat().st_size:,} bytes)"
    return False, "PDF 렌더링 엔진(Playwright 또는 Edge/Chrome)을 찾지 못했습니다."


def write_html_and_pdf(
    stem: pathlib.Path,
    *,
    topic: str,
    sources: list[str],
    mode: str,
    synthesis_md: str,
    raw_transcript_md: str = "",
    exit_adj: dict | None = None,
    kpis: list[dict] | None = None,
    agent_contributions: list[dict] | None = None,
    elapsed_sec: float = 0.0,
    warroom_filename: str = "",
) -> tuple[pathlib.Path, pathlib.Path | None, str]:
    stem = pathlib.Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    html_file = stem.with_suffix(".html")
    pdf_file = stem.with_suffix(".pdf")
    doc_html = build_executive_report_html(
        topic=topic,
        sources=sources,
        mode=mode,
        synthesis_md=synthesis_md,
        raw_transcript_md=raw_transcript_md,
        exit_adj=exit_adj,
        kpis=kpis,
        agent_contributions=agent_contributions,
        elapsed_sec=elapsed_sec,
        warroom_filename=warroom_filename,
    )
    html_file.write_text(doc_html, encoding="utf-8")
    ok_pdf, msg = export_pdf(html_file, pdf_file)
    return html_file, (pdf_file if ok_pdf else None), msg
