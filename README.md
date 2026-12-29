# 🏛️ AI Room Meeting for Antigravity (`/ai-room-meeting` v2.0)

> **Antigravity LUCA가 수석 오케스트레이터(팀장)가 되어 Claude Code CLI · Codex CLI · Aside Browser를 하나의 회의실·협업팀으로 지휘하고, 1페이지 인포그래픽 최종 보고서(HTML + A4 PDF)와 실시간 협업 워룸까지 발행하는 멀티에이전트 스킬**

$$\text{System} = \text{JEV} \times \text{Gemini Decision 2} \times \text{AI-Room}\big(\text{Antigravity} \times \text{Claude Code CLI} \times \text{Codex CLI} \times \text{Aside} \times \text{Neurosymbolic} \times \text{Deep Twin}\big)$$

단일 AI에게 보고서 작성과 검수를 동시에 맡기면 스스로 지어낸 숫자나 인과 오류를 그대로 통과시키기 쉽습니다. **`ai-room-meeting-for-antigravity`**는 **‘만드는 AI’와 ‘검사하는 AI’를 100% 분리**하고, 팀장인 **Antigravity LUCA**가 합친 완성본조차 **Claude Code CLI와 Codex CLI 두 외부 AI에게 동시 최종 검수**를 받도록 설계된 Antigravity 전용 스킬·플러그인입니다.

---

## 1. 무엇을 할 수 있나? (2대 트랙 × 2대 뷰 모드)

| 실행 트랙 | 이렇게 말하면 (`/ai-room-meeting`) | 산출물 |
|---|---|---|
| **트랙 A: 3대 AI 블라인드 회의** | `"/ai-room-meeting 이 엑셀 원본이랑 보고서 초안 숫자 맞는지 회의실 돌려줘"`<br>`"/ai-room-meeting 이번 git 변경분에 보안·동시성 버그 없는지 검수해줘"` | 1차 독립 검토 → 2차 블라인드(`참석자 A/B`) 상호 타격 → 3차 LUCA 종합 **HTML + A4 PDF 보고서** & **6축 리플레이 워룸** |
| **트랙 B: DAG 분업 제작 & 교차검수** | `"/ai-room-meeting 이 자료로 클로드·코덱스랑 나눠서 분석글, PPT 3장, 안내 이미지, 대시보드 만들어줘"` | 글·코드·이미지·PPTX·단일 HTML 대시보드 + 제3자 심판 기록 + **HTML + A4 PDF 최종 보고서** |

### ⚡ 해답 중심 모드 vs 🎬 실시간 협업 시각화 모드

| 모드 | 호출 방식 | 특징 |
|---|---|---|
| **⚡ 해답 중심 모드 (기본)** | 일반 명령 (`--live` 생략) | 별도 창을 띄우지 않고 고속 실행하여 **`3초 직관 브리핑 (M=1 / M=0)` + HTML·PDF 최종 보고서**를 즉시 도출 *(저장된 워룸 HTML로 사후 리플레이도 가능)* |
| **🎬 실시간 협업 시각화 모드** | **"실시간으로 보여줘"** 또는 `--live` | 실행과 동시에 로컬 SSE 워룸(`http://127.0.0.1:<port>`)을 **Aside 브라우저(또는 기본 브라우저)**에 자동 오픈하여 **6축 노드의 실시간 초시계, 블라인드 교차 검수 광선(Beam), 도착 순 말풍선 피드, 제3자 심판 등판**을 생중계 |

```text
대표님 ── 1회 지시 ──▶ [0차 입구 게이트] JEV Router × Gemini Decision 2 (0-Token 심판) × Ontology × Deep Twin
                            │
                            ▼
                 👑 Antigravity LUCA (총괄 오케스트레이터 · 의장 · 최종 보고서 집필)
                    ├── 🧠 Claude Code CLI (claude) : 논리 비약 · 원인 오판 · 인과 오류 · 코드 동시성 감사
                    ├── 📊 Codex CLI (codex)        : 원본 수치 전수 재계산(% vs %p, 가중평균) · 이미지/PPTX/문서 생성
                    └── 🌐 Aside Browser (aside)    : 로그인 웹(Guard) · 무API키 유튜브 실시간 조사 · PC/폰 화면 검수
                            │
                            ▼
                 [4차 출구 심판] Gemini Decision 2 인식론 무결성(epistemic_noul) & 5축 곱셈 신뢰지수 인증
                            │
                            ▼
                 📄 최종 보고서 동시 발행 (HTML + A4 PDF: 1페이지 요약·인포그래픽 + 본문 + 4대 AI 역할분담 + 약어해설)
```

---

## 2. 4대 AI 에이전트 + 뉴로심볼릭 이중게이트 역할 분담

| 에이전트 / 계층 | 실행 엔진 | 핵심 담당 역할 |
|---|---|---|
| **👑 Antigravity LUCA** | 현재 Antigravity 세션 & `agy` | 총괄 기획(`plan.json`), `'그래서?'` 현장 병목·공통 맹점 추궁, 시뮬레이션 대시보드 통합, **최종 보고서(HTML·PDF) 및 1페이지 인포그래픽 직접 집필** |
| **🧠 Claude Code CLI** | `claude -p` | 논리 비약, 원인 오판(기저 추세 무시), 과장 표현 및 차트 색상 의미 반전 적발, 아키텍처·동시성 감사, 제3자 심판(`Arbitrator`) |
| **📊 Codex CLI (ChatGPT)** | `codex exec` | 원본 시트 전수 재계산(`%` vs `%p`, 환자/거래 가중평균, 수익성 착시, 출처 없는 환각 통계 적발), 이미지·PPTX·XLSX·DOCX 제작, 제3자 심판 |
| **🌐 Aside Browser** | `aside exec` / `aside repl` | 사용자 로그인 세션 공유 기반 실시간 웹 조사(`--permission guard` 고정), `YOUTUBE_API_KEY` 없는 유튜브 조사, 완성 HTML의 PC(`1280×800`)·폰(`390×844`) 가로 넘침 `0px` 시각 QA |
| **🧭 JEV × Gemini Decision 2** | `cog_gate.py` | 0차 입구 경로 라우팅 및 4차 출구 인식론 무결성(`epistemic_noul`, 출력 토큰 `0`) 독립 심판, 6대 고위험 영역 `human_approval_required` 강제 |
| **🧬 Ontology × Deep Twin** | SQLite · Port 5050 · TacitRules | 좌뇌 기호 제약 및 CEO 의사결정 원칙·반대가설(Pre-mortem) 자동 인출, 가상/외부 기관 자료와 내부 실데이터 간 인식론적 혼입 차단 |

---

## 3. 최종 보고서 표준 규격 (`HTML` + `A4 PDF` 자동 동시 발행)

모든 회의와 협업 작업은 **Antigravity LUCA**가 집필한 단일 `.html`과 인쇄 최적화 **A4 `.pdf`**로 동시 저장됩니다 (`examples/가상병원_실적검증/`에서 실제 생성본을 바로 확인하실 수 있습니다):

1. **1페이지 고정 (`Cover · 핵심 요약 & 듀얼 벡터 인포그래픽`)**:
   - 두괄식 결론 1문장 + **`추천 행동 (M=1)` / `보류·기각 행동 (M=0)`** + 핵심 KPI 카드 4종
   - **4대 AI × 이중게이트 협업 구조도 SVG** + **5축 곱셈 거버넌스 신뢰지수 바 차트 SVG**
2. **상세 검증 본문 (2페이지~)**:
   - 확인된 오류 및 원본 재계산 검증표 · 쟁점별 의견 대립(실명 병기, 다수결 은폐 금지) · 모두가 놓친 공통 맹점(확정 팩트 vs 확인 불가 vs 미래 예측 추정치 3단 분리) · 1·2차 파급효과별 다음 행동
3. **4대 AI 에이전트 역할 분담 및 기여 요약 카드**:
   - `Antigravity LUCA`, `Claude Code CLI`, `Codex CLI`, `Aside Browser`가 각각 이번 과업에서 실제로 수행한 역할과 핵심 적발·제작 성과를 1페이지 카드로 요약
4. **약어 및 핵심 용어 설명 (`Glossary`)**:
   - `LUCA`, `AGY`, `CLI`, `JEV`, `Gemini Decision 2 (noul)`, `Neurosymbolic`, `Deep Twin`, `M=1/M=0`, `% vs %p`, `가중평균`, `Brier Score`, `DAG`, `PII` 등 모든 약어를 비개발자도 즉시 이해할 수 있도록 쉬운 한국어로 해설

---

## 4. H-100 적대적 자가진화 벤치마크 실측 결과 (`v1.0 ➔ v2.0`)

Claude Code CLI와 Codex CLI가 `/ai-room-meeting` 자신의 소스 코드 6종을 적대적으로 교차 감사(Red-Team Pre-Mortem)하여 적발한 10대 보안·인식론·프로세스·렌더링 취약점을 전수 교정했습니다.

| 검증 항목 | v1.0 초기본 | v2.0 진화본 | 핵심 개선 내용 |
|---|:---:|:---:|---|
| **H-100 적대적 손실 함수 $L(x)$** | `1.0000` (`0/10`) | **`0.0000` (`10/10`)** | 시크릿 하드 차단(`--git-diff` `.env`/토큰 원천 제외), NFKC·무하이픈 주민번호 최선단 차단, 가짜 폴백 점수 폐지, Windows 프로세스 트리 종료(`taskkill /F /T`), 저장형 XSS 살균, 실시간 워룸 `seq` 차분 렌더링 |
| **핵심 기능 회귀 단위 테스트** | `10 / 10` | **`12 / 12 OK`** | 블라인드 2차 검수, 타 AI 교차검수, 제3자 심판, 페일오버, Aside 웹·유튜브·화면 QA, Windows 네이티브 PDF 추출, `doctor --ping`, 6축 곱셈 공식 |
| **실전 E2E 보고서 시각 QA** | - | **`0px` 넘침 / 오류 `0`건** | PC(`1280×800`) · 모바일(`390×844`) 실화면 캡처 및 9페이지 A4 PDF 레이아웃 검증 완료 |

---

## 5. 빠른 설치 및 준비 확인 (Quick Start)

### 준비물
- **Python 3.10+** (`openpyxl`, `markdown`, `python-pptx`, `python-docx`, `Pillow`, `pymupdf`)
- **Node.js 18+** (A4 PDF 고해상도 출력 및 Playwright 폴백용, 선택)
- **4대 CLI 로그인 (구독 계정 그대로 사용, 별도 유료 API 과금 불필요):**
  - Antigravity CLI (`agy`) · Claude Code CLI (`claude`) · Codex CLI (`codex`) · Aside Browser (`aside`)
  - *(선택)* `.env`에 `OPENROUTER_API_KEY` 및 `GEMINI_API_KEY`가 있으면 실시간 `JEV × Gemini Decision 2 (0-Token)` API 심판이 자동 결합되며, 없어도 결정론적 5축 기호 게이트로 안전하게 자립 작동합니다.

### 원클릭 설치 (Windows / macOS / Linux)

```powershell
git clone https://github.com/sunjongos/ai-room-meeting-for-antigravity.git
cd ai-room-meeting-for-antigravity

# 필수 파이썬 패키지 확인·설치 + Antigravity 전역 스킬(~/.gemini/config/skills/ai-room-meeting) 등록 + doctor 점검
python install.py
```
*(Windows PowerShell에서는 `.\install_windows.ps1`을 실행하셔도 됩니다. 또는 이 저장소 폴더 자체를 Antigravity에서 열면 `.agents/skills.json`을 통해 설치 없이 즉시 `/ai-room-meeting`이 활성화됩니다.)*

### 4대 CLI 실제 호출(`"연결됨"`) 점검

```powershell
# 빠른 상태·버전·로그인 점검
python -X utf8 skills/ai-room-meeting/scripts/team.py doctor

# 자신(agy) 외 claude · codex · aside에 실제로 말을 걸어 "연결됨" 응답까지 확인 (전체 권한 해제 옵션 미사용)
python -X utf8 skills/ai-room-meeting/scripts/team.py doctor --ping
```

---

## 6. CLI 직접 실행 예시

```powershell
$S = "skills/ai-room-meeting/scripts"

# 1) [해답 중심 모드] 엑셀 원본 + 보고서 초안 3대 AI 블라인드 검증 회의 -> HTML + A4 PDF 보고서 발행
python -X utf8 "$S/meeting.py" "보고서 초안 숫자가 원본과 맞는지 검증하고 증설 여부를 판단해 줘" `
  examples/가상병원_실적검증/원본_가상병원.xlsx examples/가상병원_실적검증/보고서초안.md --out 결과폴더

# 2) [실시간 협업 시각화 모드] Aside 브라우저에 6축 실시간 워룸을 띄워 토론·검수 과정을 생중계!
python -X utf8 "$S/meeting.py" "안건" 원본.xlsx 초안.md --live --open aside --out 결과폴더

# 3) Git 변경분 코드·보안·동시성 3대 AI 교차 감사 (.env·토큰 파일 자동 제외 + 시크릿 하드 차단)
python -X utf8 "$S/meeting.py" "이번 변경분의 레이스 컨디션과 보안 취약점 검토" --git-diff --mode code --out 결과폴더

# 4) DAG 협업 제작 점검 및 실행 (만든 AI != 검수 AI + 제3자 심판 + 최종보고서 HTML/PDF 자동 발행)
python -X utf8 "$S/team.py" check plan.json
python -X utf8 -u "$S/team.py" run plan.json --live --out 결과폴더

# 5) 통합 완성본 Aside 실화면(PC·폰) 촬영 및 클로드+챗GPT 동시 최종 검수
python -X utf8 "$S/team.py" snap 완성본.html --out 결과폴더
python -X utf8 "$S/team.py" review 완성본.html 결과폴더/화면_PC.png 결과폴더/화면_폰.png --source 원본.xlsx --out 결과폴더
```

### 단위 테스트 & H-100 진화 벤치마크 실행 (실제 AI 호출·과금 없음)

```powershell
python -X utf8 -B tests/test_ai_room_meeting.py -v
python -X utf8 -B tests/benchmark_evolution.py
```

---

## 7. 보안 · 개인정보 · 한계 안내

- **시크릿 영구 차단 & 개인정보 사전 게이트:** 입력 자료는 Google, Anthropic, OpenAI로 전송됩니다. API 키·토큰(`sk-`, `AIza`, `ghp_`, `PRIVATE KEY` 등)은 `--allow-pii` 옵션으로도 절대 전송되지 않으며, 주민등록번호(하이픈 유무·전각 포함)·휴대전화(`+82` 포함)·이메일·환자 식별 항목은 외부 전송 전 최선단에서 차단됩니다.
- **수동 마스킹 권장:** 사람 이름만 적힌 경우, 기관 내부 기밀, 이미지 속 글자는 정규식만으로 완벽히 걸러지지 않으므로 투입 전 가린 사본을 사용하십시오.
- **최종 판단의 주체:** 이미 존재하는 숫자와 논리 모순을 잡아내는 데는 매우 강력하지만, 미래 예측에서는 세 AI가 함께 틀릴 수 있습니다. **최종 의사결정은 항상 사람(대표님)이 내립니다.**
