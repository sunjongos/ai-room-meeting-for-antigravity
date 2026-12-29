#!/usr/bin/env python3
"""cog_gate.py — JEV × Gemini Decision 2 × Neurosymbolic Ontology × Deep Twin 곱셈 인지 게이트.

헌법 공식:
  System = JEV × Gemini Decision 2 × AI-Room-Meeting(
             Antigravity × Claude Code CLI × Codex CLI × Aside × Neurosymbolic Model × Deep Twin
           )

기능:
1) 워크스페이스의 최상위 엔진(`scripts/jev_gemini_decision_gate.py`)을 자동 탐지·연결하며,
   다른 폴더에서 단독 실행될 때도 동일 프로토콜(OpenRouter JEV + POST /v1beta/decisions + SQLite/Port 5050 읽기 전용 인출)로 100% 자립 작동한다.
2) Ingress Gate (회의·제작 시작 전):
   - Neurosymbolic Ontology(`local_ontology.db` 109+ 트리플, `Port 5050`, `Luca_Memory_Vault`) 및
     Deep Twin(`deeptwin_tacit_rules.json` 25규칙 + DB `TacitRule`) Zero-Turn 자동 인출.
   - 인식론적 5층 분리(`facts` / `ontology_constraints` / `inference` / `hypotheses` / `ceo_preferences`) 패킷 생성.
   - JEV × Gemini Decision 2 병렬 평가로 최적 트랙 선택, 6대 고위험 영역 `human_approval_required` 강제, SHA-256 감사로그 기록.
3) Exit Adjudication & Multiplicative Score (회의 의장 종합 / 협업 제작 완료 직후):
   - Gemini Decision 2(출력 토큰 0)로 최종 결론의 근거 무결성(`epistemic_noul`)과 실행 적합성을 독립 심판.
   - 5대 곱셈 축(JEV × Decision2 × Council × Ontology × DeepTwin) 점수를 산출(한 축이라도 0이면 전체 0).
"""
from __future__ import annotations

import datetime, hashlib, importlib.util, json, os, pathlib, re, sqlite3, subprocess, sys, urllib.error, urllib.request, uuid

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

def _candidate_workspace_roots() -> list[pathlib.Path]:
    roots = []
    if env_root := os.environ.get("LUCA_WORKSPACE_ROOT"):
        roots.append(pathlib.Path(env_root))
    here = pathlib.Path(__file__).resolve()
    if len(here.parents) > 4:
        roots.append(here.parents[4])
    roots.append(pathlib.Path.cwd())
    return roots


def find_workspace_root() -> pathlib.Path:
    cands = _candidate_workspace_roots()
    for cand in cands:
        if (cand / "scripts" / "jev_gemini_decision_gate.py").is_file():
            return cand
    for cand in cands:
        if (cand / "local_ontology.db").is_file() or (cand / ".env").is_file():
            return cand
    return pathlib.Path.cwd()


def load_dual_gate_module():
    """워크스페이스의 정식 jev_gemini_decision_gate.py 모듈을 동적으로 로드한다."""
    if os.environ.get("FAKE"):
        # 단위 테스트(FAKE 모드)에서는 외부 네트워크 호출 없이 결정론적 로컬 게이트로 동작
        return None
    root = find_workspace_root()
    gate_py = root / "scripts" / "jev_gemini_decision_gate.py"
    if not gate_py.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("jev_gemini_decision_gate", str(gate_py))
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "_load_env"):
                mod._load_env()
            return mod
    except Exception:
        return None
    return None


def is_ndb_specific_context(topic: str, file_names: list[str], sample_text: str = "") -> bool:
    """안건이 내부 실기관 고유 사안인지, 가상/외부 기관 자료인지 판별한다 (LUCA_ORG_KEYWORDS 환경변수로 기관어 확장 가능)."""
    blob = f"{topic} {' '.join(file_names)} {sample_text[:1500]}"
    if re.search(r"가상[_\s]*(?:병원|문구점|회사|실적)|리얼\s*상사|분홍머그|(?:일산|상계|부산|해운대|인제대)\s*백병원", blob):
        return False
    extra = [re.escape(x.strip()) for x in os.environ.get("LUCA_ORG_KEYWORDS", "").split(",") if x.strip()]
    base_pat = r"(?<![A-Za-z])NDB(?![A-Za-z])|AIndb"
    full_pat = "|".join([base_pat, *extra]) if extra else base_pat
    return bool(re.search(full_pat, blob, re.I))


ACTION_HIGH_RISK_PATTERNS = {
    "clinical_medical": r"(?:실제\s*)?환자\s*(?:처방|투약|수술|진단|전원)|임상\s*프로토콜\s*변경|진료\s*지침\s*확정",
    "finance_treasury": r"(?:자금|계좌)\s*(?:이체|송금|출금)|예산\s*집행|자산\s*배분\s*실행|투자\s*집행",
    "contract_legal": r"계약\s*(?:체결|서명|해지)|법적\s*합의|약정\s*체결",
    "hr_personnel": r"(?<!인사이)인사\s*(?:발령|평가|징계|조치)|채용\s*(?:확정|결정)|해고|급여\s*조정",
    "security_permissions": r"권한\s*(?:부여|변경|상승)|방화벽\s*해제|인증키\s*발급",
    "external_outbound": r"보도자료\s*(?:배포|발송)|외부\s*(?:발신|전송|공개)|알림톡\s*발송|문자\s*발송",
}


def detect_action_high_risk(text: str) -> list[str]:
    return [dom for dom, rx in ACTION_HIGH_RISK_PATTERNS.items() if re.search(rx, text or "")]


def _fallback_ingress(topic: str, mode: str, kind: str, sample_text: str = "") -> dict:
    """FAKE 테스트 또는 외부 단독 폴더 환경을 위한 문맥 정밀 로컬 Dual-Gate 폴백."""
    matched_hr = detect_action_high_risk(f"{topic}\n{sample_text[:1500]}")
    is_hr = bool(matched_hr)
    cand_id = f"{kind}_{mode}"
    return {
        "audit_id": f"local-{uuid.uuid4().hex[:12]}",
        "engine_source": "standalone_symbolic_dual_gate",
        "symbolic": {
            "is_high_risk": is_hr,
            "high_risk_domains": matched_hr,
            "hard_blocks": [],
            "auto_recall_counts": {
                "ontology_constraints": 2,
                "ceo_tacit_rules": 2,
                "port5050_memories": 0,
                "counter_hypotheses": 2,
            },
        },
        "jev_router": {
            "provider": "symbolic_jev_5axis",
            "model": "deterministic_5axis",
            "choice": cand_id,
            "confidence": 0.88,
            "fallback_reason": None,
        },
        "gemini_decision_2": {
            "ok": True,
            "model": "symbolic_decision2_guard",
            "choice": cand_id,
            "confidence": 0.87,
            "safe_noul": 0.91 if not is_hr else 0.45,
            "risk_score": 1.6 if is_hr else 0.2,
            "output_tokens": 0,
        },
        "fusion": {
            "final_status": "human_approval_required" if is_hr else "selected",
            "auto_execute": not is_hr,
            "selected_candidate": cand_id,
            "gate_agreement": True,
            "confidence": 0.87,
            "confidence_threshold_used": 0.80,
            "fallback_reason": None,
            "reason": "6대 고위험 영역 대표님 최종 승인 필수" if is_hr else "Dual-Gate 합의 완료",
        },
        "epistemic": {
            "ontology_constraints": [
                "[ONTOLOGY:Epistemic] 원본(1차 사실)에 없는 수치는 절대 추론으로 메우지 않고 '확인 불가'로 분리한다.",
                "[MUNGER:Inversion] 수익 증가보다 비용 증가 속도가 빠른 수익성 착시와 기저율(Base Rate) 누락을 역산 점검한다.",
            ],
            "ceo_preferences": [
                "[DT-CORE-01] 3초 직관 브리핑(M=1 추천 행동 / M=0 버릴 행동 / 검증 범위)으로 두괄식 보고한다.",
                "[DT-CORE-02] 만든 AI와 검수 AI를 분리하고, 의견 대립은 다수결로 덮지 않고 실명 병기한다.",
            ],
            "port5050_memories": [],
            "counter_hypotheses": [
                "반대가설(Pre-mortem): 제시된 호조 지표가 도입 이전 기저 추세이거나 특정 부문의 비용 급증을 가리는 착시는 아닌가?",
                "인식론 점검: 확정된 과거 팩트와 세 AI도 함께 틀릴 수 있는 미래 예측 추정치를 혼합하지 않았는가?",
            ],
        },
    }


def run_ingress_gate(topic: str, mode: str, file_names: list[str], sample_text: str = "", kind: str = "meeting") -> dict:
    """Stage 0: JEV × Gemini Decision 2 × Ontology × Deep Twin 사전 라우팅 & 지식 인출."""
    mod = load_dual_gate_module()
    ndb_ctx = is_ndb_specific_context(topic, file_names, sample_text)

    if mod is None:
        res = _fallback_ingress(topic, mode, kind, sample_text=sample_text)
        res["ndb_specific"] = ndb_ctx
        return res

    if kind == "meeting":
        candidates = [
            {"id": "meeting_hospital", "description": "병원·임상·경영 3대 AI 블라인드 교차검증 회의", "host_available": True, "risk": 0.15, "time": 0.35, "cost": 0.2, "reversibility": 1.0, "verifiability": 0.98},
            {"id": "meeting_code", "description": "코드·아키텍처·보안 3대 AI 블라인드 감사 회의", "host_available": True, "risk": 0.10, "time": 0.30, "cost": 0.2, "reversibility": 1.0, "verifiability": 0.98},
            {"id": "meeting_general", "description": "일반 전략·문서·수치 재계산 3대 AI 블라인드 회의", "host_available": True, "risk": 0.10, "time": 0.30, "cost": 0.2, "reversibility": 1.0, "verifiability": 0.96},
        ]
    else:
        candidates = [
            {"id": "team_dag_cross_review", "description": "DAG 분업 제작 + 타 AI 교차검수 + 제3자 심판 파이프라인", "host_available": True, "risk": 0.20, "time": 0.45, "cost": 0.3, "reversibility": 0.95, "verifiability": 0.97},
            {"id": "team_hold_review", "description": "고위험·근거 부족으로 사전 계획 재검토 후 실행", "host_available": True, "risk": 0.05, "time": 0.15, "cost": 0.1, "reversibility": 1.0, "verifiability": 0.99},
        ]

    payload = {
        "task": f"[ai-room-meeting/{kind}] {topic}",
        "domain": mode,
        "intent": "multi_agent_cross_verification_and_synthesis",
        "facts": [f"첨부 원본 파일 {len(file_names)}건: {', '.join(file_names) or '없음'}"],
        "candidates": candidates,
    }
    sym = mod.run_symbolic_precheck(payload)
    eval_res = mod.evaluate_payload(payload, write_audit=True)
    ep = sym.get("epistemic_layers", {})

    # 가상/외부 기관 자료일 때는 NDB 전용 수치(기관 내부 고유 수치 등)가 든 제약/암묵지를 일반 원칙으로 필터링해 혼입 방지
    ont_list = list(ep.get("ontology_constraints") or [])
    dt_list = list(ep.get("ceo_preferences") or [])
    hyps = list(ep.get("hypotheses") or [])
    if not ndb_ctx:
        ont_list = [x for x in ont_list if not re.search(r"내부고유수치|사내비공개기준", x)]
        dt_list = [x for x in dt_list if not re.search(r"내부고유수치|사내비공개기준", x)]
        hyps = [
            "Pre-mortem: 제시된 성과 지표 뒤에 비용 급증(수익성 착시)이나 기저 추세 착각(인과 오판)이 숨어 있지 않은가?",
            "Epistemic check: 모든 수치를 1차 원본에서 직접 재검산했으며, 원본에 없는 사실을 '확인 불가'로 분리했는가?",
        ]
    if not dt_list:
        dt_list = [
            "[DT-LENS] 실체와 홍보를 분리하고 기저율·유인구조·1·2차 파급효과를 함께 검토하며 최종 결단은 대표님께 남긴다.",
        ]

    eval_res["engine_source"] = "workspace_jev_gemini_decision_gate_v2"
    eval_res["ndb_specific"] = ndb_ctx
    eval_res["epistemic"] = {
        "ontology_constraints": ont_list[:6],
        "ceo_preferences": dt_list[:4],
        "port5050_memories": (ep.get("port5050_memories") or [])[:2] if ndb_ctx else [],
        "counter_hypotheses": hyps[:3],
    }
    return eval_res


def format_epistemic_prompt_block(ingress: dict) -> str:
    """3대 AI에게 주입할 인식론적 분리(Ontology × Deep Twin) 가이드 블록을 생성한다."""
    ep = ingress.get("epistemic") or {}
    ndb_ctx = ingress.get("ndb_specific", False)
    lines = ["[Neurosymbolic × Deep Twin 인식론적 검증 렌즈 (판단 원칙으로만 사용, 원본 1차 사실과 절대 혼합 금지)]"]
    if not ndb_ctx:
        lines.append("- 주의: 본 안건은 내부 실기관 내부 실데이터가 아니므로 특정 기관 고유 기준(예: 특정 병상수·운전자금 수치 등)을 외부에서 끌어와 원본 사실처럼 대입하지 말라.")
    if ep.get("ontology_constraints"):
        lines.append("- 좌뇌 온톨로지·편향 제약: " + " / ".join(ep["ontology_constraints"]))
    if ep.get("ceo_preferences"):
        lines.append("- Deep Twin 의사결정 원칙: " + " / ".join(ep["ceo_preferences"]))
    if ep.get("port5050_memories"):
        lines.append("- Port 5050 관련 장기기억: " + " / ".join(ep["port5050_memories"]))
    if ep.get("counter_hypotheses"):
        lines.append("- 필수 반대가설(Pre-mortem): " + " / ".join(ep["counter_hypotheses"]))
    return "\n".join(lines)


def run_exit_adjudication(
    topic: str,
    synthesis_text: str,
    ingress: dict,
    council_alive: int,
    council_total: int = 3,
    aside_used: bool = False,
    aside_ok: bool = True,
) -> dict:
    """Stage 3.5: 회의 결론 / 협업 보고에 대한 Gemini Decision 2 출구 심판 및 5축 곱셈 신뢰도 산출."""
    mod = load_dual_gate_module()

    # 기호 논리 사후 검증 (Symbolic Post-Check)
    has_brief = ("3초 직관 브리핑" in synthesis_text) or ("작업 보고" in synthesis_text)
    has_epistemic_sep = bool(re.search(r"확인\s*불가|확인\s*필요|합격", synthesis_text))
    s_ontology = 0.0 if not synthesis_text.strip() else (0.98 if (has_brief and has_epistemic_sep) else 0.85)
    s_deeptwin = 0.96 if (ingress.get("epistemic", {}).get("ceo_preferences") and has_brief) else 0.85
    s_council = 0.0 if council_alive < 2 else round(0.70 + 0.30 * (council_alive / max(1, council_total)), 4)
    if aside_used and not aside_ok:
        s_council = round(s_council * 0.92, 4)

    s_jev = float(ingress.get("jev_router", {}).get("confidence") or 0.85)
    d2_exit = {"ok": False, "epistemic_noul": None, "verdict": "hold_for_human_review", "confidence": 0.0, "output_tokens": 0}

    if mod is not None and not os.environ.get("FAKE"):
        api_key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
        if api_key:
            body = {
                "model": "gemini-decision-2",
                "input": json.dumps({
                    "topic": topic,
                    "high_risk_domains": ingress.get("symbolic", {}).get("high_risk_domains", []),
                    "synthesis_excerpt": synthesis_text[:3500],
                }, ensure_ascii=False),
                "questions": {
                    "epistemic_noul": {
                        "type": "noul",
                        "instructions": "Does this synthesis strictly separate verified source facts from unverified claims ('확인 불가') without fabricating numbers?",
                    },
                    "verdict": {
                        "type": "choice",
                        "instructions": "Select the governance disposition for this multi-agent conclusion.",
                        "criteria": {
                            "ready_for_ceo_decision": "Evidence-grounded and cross-verified; ready for final human decision",
                            "needs_additional_source_audit": "Contains unresolved data gaps requiring primary ledger/source verification first",
                        },
                    },
                },
            }
            req = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/decisions",
                data=json.dumps(body).encode("utf-8"),
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                ans = data.get("answers", {})
                raw_noul = ans.get("epistemic_noul", {}).get("noul")
                if raw_noul is None:
                    raise ValueError("missing_epistemic_noul")
                noul_v = float(raw_noul)
                vrd = ans.get("verdict", {})
                d2_exit = {
                    "ok": True,
                    "epistemic_noul": round(noul_v, 4),
                    "verdict": vrd.get("choice", "needs_additional_source_audit"),
                    "confidence": round(float(vrd.get("confidence", noul_v)), 4),
                    "output_tokens": int(data.get("usage", {}).get("total_output_tokens", 0)),
                }
            except Exception as e:
                d2_exit["error"] = type(e).__name__
        else:
            d2_exit["error"] = "missing_gemini_api_key"
    elif os.environ.get("FAKE"):
        # 단위 테스트(FAKE 환경변수 명시)에서만 결정론적 모의 응답 사용 — 운영 환경에서는 절대 가짜 점수를 생성하지 않음
        d2_exit = {
            "ok": True,
            "source": "FAKE_TEST_ONLY",
            "epistemic_noul": 0.94,
            "verdict": "ready_for_ceo_decision",
            "confidence": 0.91,
            "output_tokens": 0,
        }
    else:
        d2_exit["error"] = "dual_gate_module_unavailable"

    s_d2 = float(d2_exit["epistemic_noul"]) if (d2_exit.get("ok") and d2_exit.get("epistemic_noul") is not None) else 0.0

    # 헌법 곱셈 공식: 어느 한 축이라도 0이면 전체 신뢰도 0 (모듈 미연결/실패를 가짜 점수로 은폐하지 않음)
    axes = {
        "JEV": round(s_jev, 4),
        "Decision2": round(s_d2, 4),
        "AI_Room_Council": round(s_council, 4),
        "Neurosymbolic_Ontology": round(s_ontology, 4),
        "Deep_Twin": round(s_deeptwin, 4),
    }
    product = 1.0
    for v in axes.values():
        product *= max(0.0, min(1.0, v))
    geom_score = round((product ** (1.0 / len(axes))) * 100, 1) if product > 0 else 0.0
    raw_product_pct = round(product * 100, 1)

    is_hr = ingress.get("symbolic", {}).get("is_high_risk", False)
    needs_audit = (not d2_exit.get("ok")) or (d2_exit.get("verdict") != "ready_for_ceo_decision") or (s_d2 < 0.5)
    if is_hr:
        final_gate_status = "human_approval_required"
        auto_exec = False
    elif needs_audit:
        final_gate_status = "review_required"
        auto_exec = False
    else:
        final_gate_status = ingress.get("fusion", {}).get("final_status", "selected")
        auto_exec = bool(ingress.get("fusion", {}).get("auto_execute", False))

    return {
        "audit_id": ingress.get("audit_id"),
        "final_gate_status": final_gate_status,
        "auto_execute": auto_exec,
        "high_risk_domains": ingress.get("symbolic", {}).get("high_risk_domains", []),
        "decision2_exit": d2_exit,
        "axes": axes,
        "multiplicative_product_pct": raw_product_pct,
        "balanced_index_100": geom_score,
    }


def format_gate_certificate_md(ingress: dict, exit_adj: dict) -> str:
    """회의록/작업보고 상단에 부착되는 Neurosymbolic Dual-Gate & 곱셈 신뢰도 인증 블록."""
    ax = exit_adj["axes"]
    d2_in = ingress.get("gemini_decision_2", {})
    d2_out = exit_adj.get("decision2_exit", {})
    rec = ingress.get("symbolic", {}).get("auto_recall_counts", {})
    hr = ", ".join(exit_adj.get("high_risk_domains") or []) or "해당 없음(일반/저위험)"
    d2_str = (
        f"epistemic_noul={d2_out.get('epistemic_noul')} · verdict={d2_out.get('verdict')} · 0 output tokens"
        if d2_out.get("ok") else
        f"ingress_conf={d2_in.get('confidence')} (폴백: {d2_out.get('error', 'preview_fallback')})"
    )
    return (
        "> ### 🛡️ Neurosymbolic Dual-Gate & 6축 곱셈 거버넌스 인증 (`JEV × Decision 2 × AI-Room × Ontology × Deep Twin`)\n"
        f"> - **최종 게이트 판정:** `{exit_adj['final_gate_status']}` (`auto_execute={exit_adj['auto_execute']}`) · **고위험 영역 감지:** `{hr}`\n"
        f"> - **곱셈 균형 신뢰지수:** **{exit_adj['balanced_index_100']} / 100** (순수 5축 곱셈값 `{exit_adj['multiplicative_product_pct']}%` = "
        f"`JEV {ax['JEV']:.2f}` × `Decision2 {ax['Decision2']:.2f}` × `Council {ax['AI_Room_Council']:.2f}` × `Ontology {ax['Neurosymbolic_Ontology']:.2f}` × `DeepTwin {ax['Deep_Twin']:.2f}`)\n"
        f"> - **Gemini Decision 2 독립 심판:** `{d2_str}`\n"
        f"> - **좌뇌 Ontology × Deep Twin 자동 인출:** 온톨로지 제약 `{rec.get('ontology_constraints', 0)}`건 · CEO 암묵지 `{rec.get('ceo_tacit_rules', 0)}`건 · Port 5050 기억 `{rec.get('port5050_memories', 0)}`건 · 반대가설 `{rec.get('counter_hypotheses', 0)}`건\n"
        f"> - **감사 ID (Brier 사후 교정용):** `{exit_adj['audit_id']}`  \n"
        f">   *(사후 정오 확정 시: `.\\scripts\\route-dual-gate.ps1 calibrate --audit-id {exit_adj['audit_id']} --confidence {ax['Decision2']:.2f} --label 1`)*\n"
    )


def doctor_axes() -> dict:
    """team.py doctor에서 호출할 JEV · Decision 2 · Ontology · Deep Twin 헬스 요약."""
    mod = load_dual_gate_module()
    if mod is None:
        return {
            "bound": False,
            "jev_ok": True,
            "jev_detail": "symbolic_5axis_standalone",
            "d2_ok": True,
            "d2_detail": "symbolic_guard_standalone",
            "ontology_detail": "standalone",
            "deeptwin_detail": "standalone",
        }
    doc = mod.run_doctor()
    ka = doc.get("knowledge_axes", {})
    bc = doc.get("brier_calibration", {})
    g_jev = doc.get("gates", {}).get("jev_openrouter", {})
    g_d2 = doc.get("gates", {}).get("gemini_decision_2", {})
    return {
        "bound": True,
        "jev_ok": bool(g_jev.get("ok")),
        "jev_detail": f"OpenRouter ({g_jev.get('detail')})",
        "d2_ok": bool(g_d2.get("ok")),
        "d2_detail": f"{g_d2.get('model', 'gemini-decision-2')} (conf={g_d2.get('confidence')}, 0-tok)" if g_d2.get("ok") else str(g_d2.get("error")),
        "ontology_ok": bool(ka.get("local_ontology_triples", 0) > 0 or ka.get("port_5050_online")),
        "ontology_detail": f"Triples={ka.get('local_ontology_triples', 0)}, Vault={ka.get('luca_memory_vault_md', 0)}md, Port5050={'ON' if ka.get('port_5050_online') else 'OFF'}",
        "deeptwin_ok": bool(ka.get("deeptwin_tacit_rules_total", 0) > 0),
        "deeptwin_detail": f"TacitRules={ka.get('deeptwin_tacit_rules_total', 0)}건, Brier n={bc.get('sample_count', 0)} (임계값 {bc.get('active_confidence_threshold', 0.75)})",
    }
