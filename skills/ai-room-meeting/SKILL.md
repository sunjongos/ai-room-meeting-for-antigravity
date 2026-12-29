---
name: ai-room-meeting
description: >-
  JEV × Gemini Decision 2 이중 게이트 아래 Antigravity LUCA가 수석 오케스트레이터가 되어
  Claude Code CLI(클로드), Codex CLI(챗GPT), Aside 브라우저, Neurosymbolic Ontology, Deep Twin을
  하나의 곱셈 인지 회의실·협업팀으로 지휘하는 멀티에이전트 스킬. '/ai-room-meeting', 'AI 회의실',
  '회의실 돌려줘', '셋이 회의해', '클로드랑 코덱스 불러서', 'AI 룸 미팅', '셋이 나눠서 만들어줘',
  '실시간으로 협업 보여줘' 요청 시 반드시 사용한다.
---

# 🏛️ AI Room Meeting (`/ai-room-meeting` — `JEV × Gemini Decision 2 × 6-Axis Neurosymbolic Council`)

> **최상위 곱셈 작동 공식:**
> $$\text{System} = \text{JEV} \times \text{Gemini Decision 2} \times \text{AI-Room-Meeting}\big(\text{Antigravity} \times \text{Claude Code CLI} \times \text{Codex CLI} \times \text{Aside} \times \text{Neurosymbolic Model} \times \text{Deep Twin}\big)$$
> 어느 한 축이라도 `0`(환각·미검증·개인정보 유출·자기검수)이면 전체 신뢰도는 `0`으로 처리한다.

**Antigravity LUCA(너)**가 오케스트레이터가 되어 **JEV × Gemini Decision 2(0-output-token 독립 심판)** 이중 게이트와 **Neurosymbolic Ontology(`local_ontology.db` · `Port 5050` · `LLM-Wiki`) × Deep Twin(`28 TacitRules` · `Brier 교정`)** 위에서 **Claude Code CLI(`클로드`)**, **Codex CLI(`챗GPT`)**, **Aside Browser(`aside`)**를 지휘한다.

> **핵심 헌법 (절대 자기검수 금지 & 고위험 인간 승인):** 만든 AI는 절대 자기 결과물을 검수하지 않으며, 루카가 통합한 완성본도 `클로드 + 챗GPT` 동시 검수를 받는다. 6대 고위험 영역(진료·재무/투자·계약·인사·보안·외부발신)은 항상 `human_approval_required` (`auto_execute=false`)로 대표님 최종 결단을 거친다.

## 0. 6+2 곱셈 아키텍처 역할 분담

| 계층 / 주체 | 엔진 / 바인딩 | 핵심 역할 |
|---|---|---|
| **🧭 JEV × Gemini Decision 2** | `cog_gate.py` ↔ `jev_gemini_decision_gate.py` (`OpenRouter` + `POST /v1beta/decisions`) | **입구(0차) 라우팅 & 출구(4차) 독립 심판** — 5축 유틸리티 라우팅, 0-토큰 `safe_noul`/`epistemic_noul` 확률 판정, 6대 고위험 차단, SHA-256 감사로그 및 5축 곱셈 신뢰지수 산출 |
| **🧬 Neurosymbolic × Deep Twin** | `local_ontology.db`(109+ 트리플) + `Port 5050` + `deeptwin_tacit_rules.json`(28 규칙) | **좌뇌 기호제약 & CEO 암묵지 자동 인출** — 인식론적 5층 분리(`facts` vs `constraints` vs `ceo_preferences`), 가상/외부 자료에 내부 수치 혼입 차단, 반대가설(Pre-mortem) 강제 주입 |
| **👑 루카 (Orchestrator)** | 현재 Antigravity 세션 & `agy` | **총괄 팀장 겸 `'그래서?' 현장 부장`** — 기획(`plan.json`), 현장 병목·실행성 추궁, 단일 HTML 시뮬레이션 대시보드 통합, 3초 직관 브리핑 |
| **🧠 클로드 (Collaborator 1)** | `claude -p` (Claude Code CLI) | **논리·인과 감사 이사** — 원인 오판, 논리 비약, 차트 색상 반전(흑자/적자 색 뒤바뀜), 동시성/아키텍처 결함 감사, 제3자 심판 |
| **📊 챗GPT (Collaborator 2)** | `codex exec` (Codex CLI) | **재무·크리에이티브 팀장** — 수익성 착시 및 지어낸 통계 전수 재계산(`%` vs `%p`, 가중평균), 이미지·PPTX·XLSX·DOCX 생성, 심판 |
| **🌐 Aside (Browser Engine)** | `aside` (`exec` / `repl` / `memory`) | **브라우저 웹 에이전트** — 로그인 기반 실시간 웹 조사(`Guard` 권한), API 키 없는 유튜브 조사, PC·폰 실화면 촬영 및 가로 넘침 검수 |

> `S`는 이 `SKILL.md`가 위치한 폴더의 `scripts` 디렉터리다 (`.agents/skills/ai-room-meeting/scripts`). Windows에서는 항상 `python -X utf8`로 실행한다.

| 대표님 요청 유형 | 실행 트랙 |
|---|---|
| 보고서·숫자·전략·코드 변경분이 맞는지 다각도 검증 / 의사결정 | **트랙 A: 3대 AI 블라인드 회의** (`meeting.py`, 3번 절) |
| 글·이미지·발표자료(PPTX)·대시보드·코드를 분업 제작 및 상호 검수 | **트랙 B: DAG 협업 제작 & 교차 검수** (`team.py`, 4번 절) |
| 전략 판단 후 완성 결과물까지 일괄 제작 | **트랙 A**로 결론(`.md`) 도출 → 원본에 포함해 **트랙 B** 실행 |

### ⚡ 2가지 표시·실행 모드 (해답 중심 모드 vs 실시간 협업 시각화 모드)

대표님 요청에 따라 모든 회의(`meeting.py`)와 협업 제작(`team.py run`)은 **두 가지 모드**로 명확히 나뉜다:

| 모드 | 언제 쓰는가 (트리거 표현) | CLI 옵션 | 작동 방식 |
|---|---|---|---|
| **1) ⚡ 해답 중심 모드 (기본)** | "회의실 돌려줘", "검증해서 결론만 빨리 알려줘" | 옵션 생략 (또는 `--view answer`) | 별도 중계 창을 띄우지 않고 백그라운드에서 고속 실행 후 **3초 직관 브리핑과 최종 해답**을 바로 보고한다. *(단, 저장된 HTML 상단의 `[🎬 AI 협업 과정 보기]` 탭을 누르면 언제든 리플레이 가능)* |
| **2) 🎬 실시간 협업 시각화 모드** | **"실시간으로 보여줘"**, **"협업 과정 보여줘"**, **"회의 중계해줘"**, **"일하는 거 구경하게"** | `--live` (브라우저 지정: `--open aside\|browser\|none`) | 실행 즉시 로컬 실시간 SSE 워룸(`http://127.0.0.1:<포트>`)을 Aside 브라우저(또는 기본 브라우저)에 띄워, **루카·클로드·코덱스·어사이드 4대 노드의 실시간 초시계, 교차 검수 광선(Beam), 도착 순 말풍선 피드, 제3자 심판 등판**을 생중계한다! |

*(단일 AI로 1분 안에 끝나는 단순 질의에는 호출하지 않는다. 회의는 약 2~4분, 협업 제작은 3~10분 소요된다.)*

---

## 1. 4대 CLI 환경 점검 및 실호출 연결 시험 (`doctor` / `doctor --ping`)

처음 실행하거나 연결 상태를 확인할 때 아래 명령을 실행한다(기존 설치를 덮어쓰거나 설정을 바꾸지 않으며, `--dangerously-*`나 `--permission full-access` 같은 전체 권한 해제 옵션은 절대 쓰지 않는다):

```powershell
# 빠른 상태·버전·로그인 점검 (2초)
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" doctor

# 4단계 실호출 연결 확인: 자신(agy='지금 대화 중') 외 claude·codex·aside에 실제 "연결됨" 응답까지 확인
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" doctor --ping
```

- Windows에서 `PATH`에 아직 등록되지 않은 신규 설치 CLI도 공식 경로(`%USERPROFILE%\.local\bin`, `%LOCALAPPDATA%\Programs\OpenAI\Codex\bin`, `%LOCALAPPDATA%\agy\bin`, `%LOCALAPPDATA%\Aside\CLI\current`)에서 자동 탐색한다.
- 미설치·미로그인 항목이 있으면 **빠진 한 곳만 한 번에 한 단계씩 쉬운 한국어로** 공식 명령(`claude auth login`, `codex login`, `agy login`, Aside 앱 로그인)을 안내하며, 비밀번호·인증번호는 절대 묻지 않는다. 한 곳이 사용량 한도 등으로 안 되면 언제 풀리는지 알리고 나머지 AI로 끝까지 진행한다.

---

## 2. 외부 전송 전 보안·개인정보 게이트 & 원본 필수 원칙

1. **원본 파일 필수 원칙 (거짓말쟁이 실험 교훈):** 원본 없이 주장만 놓고 회의하면 오류 적발률이 급락(2/6)하지만, **원본 엑셀/문서를 함께 주면 재계산으로 100%(6/6) 잡아낸다.** 수치·실적·보고서 검증 요청에 원본 파일이 빠져 있으면 먼저 원본 첨부를 권유한다(아이디어 기획 회의는 예외).
2. **개인정보·기밀 차단:** 입력 자료는 Google, Anthropic, OpenAI로 전송된다. 스크립트가 주민등록번호·휴대전화·이메일·환자 식별 항목(`환자번호/차트번호/병록번호`)을 자동 차단하지만, **사람 이름만 적힌 경우·회사/병원 기밀·이미지 속 글자**는 자동 차단되지 않으므로 전송 전 반드시 직접 열어 확인하고 마스킹 사본 여부를 대표님께 묻는다.
3. **Aside 안전 경계:** Aside는 항상 기본 `Guard` 권한(`--permission guard`)으로만 실행하며 결제·외부 발송·삭제·공식 제출은 대표님 사전 승인 없이 절대 실행하지 않는다.

---

## 3. 트랙 A: 3대 AI 블라인드 회의 (`meeting.py`)

Karpathy의 **LLM Council 3단계 프로토콜**을 CLI 구독 환경에 맞게 고도화했다:
1. **1차 독립 검토**: 루카(`agy`)·클로드(`claude`)·챗GPT(`codex`)가 서로의 답을 보지 않고 전문 렌즈(`general` / `hospital` / `code` 자동 감지)로 원본을 독립 검증·재계산한다.
2. **2차 블라인드(익명) 상호 검수**: 브랜드 편향·예의상 동조를 막기 위해 동료 의견을 `<참석자 A>`, `<참석자 B>`로 익명 셔플하여 틀린 계산과 근거 없는 인과 단정만 타격한다.
3. **3차 의장(루카) 종합 및 공통 맹점 감사**: 익명 매핑을 복원해 **[3초 직관 브리핑 (`M=1` / `M=0`)]**, **확인된 오류 표**, **의견이 갈린 점(다수결 은폐 금지)**, **모두가 놓친 맹점(Pre-mortem)**, **1·2차 파급효과**를 `.md`와 `.html`로 동시 저장한다.

```powershell
# [모드 1: ⚡ 해답 중심 모드] 조용히 실행해 최종 결론만 신속 도출
python -X utf8 ".agents/skills/ai-room-meeting/scripts/meeting.py" "안건 및 판단 질문" 원본.xlsx 초안.md --out 결과폴더

# [모드 2: 🎬 실시간 협업 시각화 모드] Aside 브라우저에 실시간 4각 편대 워룸을 띄워 토론·검수 생중계!
python -X utf8 ".agents/skills/ai-room-meeting/scripts/meeting.py" "안건 및 판단 질문" 원본.xlsx 초안.md --live --open aside --out 결과폴더

# Aside 실시간 웹 조사 + 유튜브 트렌드 조사 결합 + 실시간 생중계
python -X utf8 ".agents/skills/ai-room-meeting/scripts/meeting.py" "안건" 초안.md --aside "심평원 최근 공지 확인" --aside-youtube "관련 유튜브 키워드" --live --out 결과폴더

# 현재 저장소 Git 변경분(코드/아키텍처) 3대 AI 교차 코드 리뷰 회의
python -X utf8 ".agents/skills/ai-room-meeting/scripts/meeting.py" "이번 변경분의 레이스 컨디션·보안·엣지케이스 검토" --git-diff --mode code --out 결과폴더
```

---

## 4. 트랙 B: DAG 협업 제작 & 교차 검수 (`team.py`)

### 4-1. 계획 수립 (`plan.json`)
결과 폴더(또는 원본 폴더)에 `plan.json`을 작성한다. 상세 템플릿은 [plan_and_personas.md](./references/plan_and_personas.md)를 참고한다.

```json
{
  "goal": "누가 보고 어떤 결정을 내리게 하는 결과물인지 명확한 목표",
  "sources": ["원본.xlsx"],
  "tasks": [
    {
      "id": "분석",
      "ai": "루카",
      "aside_youtube": "필요시 유튜브 실시간 조사 검색어(선택)",
      "aside_research": "필요시 Aside 로그인 웹 조사 지시(선택)",
      "do": "구체적인 작성 지시",
      "criteria": ["모든 숫자가 원본 재계산값과 일치", "%와 %p를 구분", "인과 단정 금지"],
      "output": "분석.md",
      "review_by": "챗GPT"
    },
    {
      "id": "발표",
      "ai": "챗GPT",
      "do": "16:9 경영진 슬라이드 정확히 3장...",
      "criteria": ["정확히 3장", "원본 수치 일치", "글자 넘침·겹침 없음"],
      "inputs": ["원본.xlsx", "분석.md"],
      "output": "발표.pptx",
      "review_by": "클로드"
    }
  ]
}
```

- 이미지(`.png`, `.jpg`, `.webp`)와 오피스 문서(`.pptx`, `.xlsx`, `.docx`, `.pdf`) 생성은 반드시 `"ai": "챗GPT"`에 배정한다 (`"제미나이"` 표기도 자동으로 `"루카"`로 호환 인식됨).
- `criteria`는 검수자가 예/아니오로 판정할 수 있도록 수치·장수·금지 항목(가짜 후기/통계 금지 등)을 구체적으로 적는다.

### 4-2. 계획 점검 및 실행
```powershell
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" check plan.json

# [모드 1: ⚡ 해답 중심 모드]
python -X utf8 -u ".agents/skills/ai-room-meeting/scripts/team.py" run plan.json --out 결과폴더

# [모드 2: 🎬 실시간 협업 시각화 모드 — DAG 분업·교차검수·심판 생중계]
python -X utf8 -u ".agents/skills/ai-room-meeting/scripts/team.py" run plan.json --live --open aside --out 결과폴더
```
- 각 작업은 **[제작 → 기계 검증(`sanity`) → 타 AI 교차 검수 → 최대 2회 수정 → 미해결 시 제3자 AI 심판(`arbitrate`)]** 루프를 자동 수행하며, 완료 시 `작업보고.md`와 듀얼 뷰 리플레이가 내장된 `작업보고.html`이 함께 생성된다.
- 중단되더라도 같은 명령을 재실행하면 SHA-256 지문이 일치하는 합격 작업은 건너뛰고 이어서 실행된다.
- 완료 후 `결과폴더/작업보고.md`와 산출물을 직접 열어 확인한다.

### 4-3. 루카 최종 통합(시뮬레이션 대시보드/웹페이지) + Aside 실화면 검수 + 클로드·챗GPT 최종 감사
웹페이지·인터랙티브 시뮬레이션 대시보드(예: 비용 동결·병목 해소 토글 시 손익 전환 시뮬레이터)·시무식 퀴즈 웹앱·종합 리포트의 최종 통합은 **팀장인 루카(너)**가 단일 HTML 파일로 직접 완성한다. 통합 직후 반드시 **Aside 브라우저로 PC·모바일 화면을 촬영·점검**하고, **클로드와 챗GPT 두 외부 AI**에게 수치·논리·시각 오류(흑자선/적자선 색상 반전, 글자 넘침 등) 최종 검수를 받는다:

```powershell
# 1) Aside 브라우저로 PC(1280x800)·폰(390x844) 실화면 촬영 및 가로 넘침·깨진 이미지·JS 오류 점검
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" snap 완성본.html --out 결과폴더

# 2) 루카가 통합한 완성본 + 실화면 캡처를 클로드 & 챗GPT가 동시 최종 검수 (--by 기본값: 클로드,챗GPT)
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" review 완성본.html 결과폴더/화면_PC.png 결과폴더/화면_폰.png --source 원본.xlsx --goal "목표" --criteria "기준1" --criteria "기준2" --out 결과폴더
```

필수 수정(`must_fix`)이 나오면 수정 후 다시 `snap` → `review`를 돌린다(단순 취향 `suggest`로 2회 이상 반복하지 않는다).

---

## 5. 최종 보고서 표준 규격 (HTML + A4 PDF 동시 발행 — Antigravity LUCA 직접 집필)

모든 회의(`meeting.py`) 및 협업 작업(`team.py run` / `team.py export-report`)의 최종 보고서는 **Antigravity LUCA가 직접 총괄 집필**하며 반드시 **HTML과 A4 인쇄 최적화 PDF 2종으로 동시 발행**된다 (`exec_report.py` + `pdf_export.js` 내장):

1. **1페이지 (핵심 요약 + 시각 인포그래픽 고정, `page-break-after: always`)**:
   - **핵심 요약 박스**: 두괄식 결론 1문장 + `추천 행동 (M=1)` vs `보류·기각 행동 (M=0)` + 검증 범위·신뢰 한계
   - **핵심 KPI 카드 4종** + **고밀도 벡터 인포그래픽(SVG)**: 4대 AI × 이중게이트 협업 구조도 & 5축 곱셈 신뢰지수 바 차트
2. **본문 페이지 (Antigravity LUCA 집필 상세 검증)**:
   - 확인된 오류 및 원본 재계산 검증표, 쟁점별 의견 대립(실명 병기), 모두가 놓친 공통 맹점(팩트 vs 미래 예측 분리), 다음 행동(1·2차 파급효과)
3. **4대 AI 에이전트 역할 분담 및 기여 요약 섹션 (필수 포함)**:
   - **Antigravity LUCA (`agy`)**, **Claude Code CLI (`claude`)**, **Codex CLI (`codex`)**, **Aside Browser (`aside`)** 각각이 어떤 역할을 분담해 무엇을 적발·제작·기여했는지 4분할 카드로 명확히 요약
4. **약어 및 핵심 용어 설명 섹션 (`Glossary`, 필수 포함)**:
   - 보고서에 사용된 기술·경영·의료·통계 약어(`LUCA`, `CLI`, `JEV`, `Gemini Decision 2 / noul`, `Neurosymbolic`, `Deep Twin`, `M=1/M=0`, `% vs %p`, `가중평균`, `Brier Score`, `DAG`, `PII` 등)를 비개발자·임원진도 즉시 이해할 수 있게 쉬운 한국어로 해설

```powershell
# 루카가 직접 집필·보강한 마크다운 원고를 표준 1페이지 인포그래픽 HTML + A4 PDF 보고서로 즉시 발행할 때:
python -X utf8 ".agents/skills/ai-room-meeting/scripts/team.py" export-report 원고.md --topic "보고서 제목" --sources "원본.xlsx,초안.md" --mode hospital --out-stem "결과폴더/최종보고서"
```

채팅 브리핑 시에는 생성된 **`.html`과 `.pdf` 클릭 링크**를 함께 전달하고, 최종 결단은 대표님께서 하신다는 점을 한 줄로 명시한다.
