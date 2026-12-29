# `/ai-room-meeting` 상세 레퍼런스: `plan.json` 스키마 · 페르소나 · 베스트 프랙티스

## 1. YouTube & LLM Council 핵심 설계 원리 (내장됨)

1. **구독 기반 Zero-API-Billing 3대 CLI + Aside 브라우저 결합**:
   - 별도 유료 API 키 과금 없이 로컬에 로그인된 `agy`(Antigravity LUCA), `claude`(Claude Code Max/Pro), `codex`(ChatGPT Plus/Pro), `aside`(Aside Browser) 세션을 격리 임시 폴더(`workdir`)에서 안전하게 병렬 호출한다.
2. **Karpathy LLM Council 2단계 블라인드(익명) 상호 검수**:
   - `meeting.py`의 2차 상호 검수는 동료 모델명을 숨기고 `<참석자 A>`, `<참석자 B>`로 무작위 셔플해 전달한다. 브랜드 후광효과(특정 모델 답안에 무비판적 동조)를 차단하고, 3차 의장(루카) 단계에서만 매핑을 복원해 실명 회의록을 작성한다.
3. **"모두가 놓친 맹점 (What Did Everyone Miss?)" 메타 감사**:
   - 세 모델이 동시에 빠지기 쉬운 기저율(Base Rate) 무시, 생존자 편향, 2차 파급효과(병목 전이·인건비 가위효과 등)를 3차 의장 종합에서 별도 섹션으로 강제 점검한다.
4. **절대 자기검수 금지 & 제3자 심판(Arbitrator)**:
   - `maker != reviewer`를 스키마 로더에서 강제하며, 2회 수정 후에도 `must_fix`가 남으면 `maker`도 `reviewer`도 아닌 **제3의 AI**가 원본과 `criteria`만으로 유효(`valid`) / 기각(`invalid`)을 판정한다.
   - 루카가 최종 통합한 완성본(`완성본.html` 등)은 `team.py review`의 기본값 `--by 클로드,챗GPT`로 두 외부 AI가 동시 검수한다.

---

## 2. `plan.json` 필드 규격

```json
{
  "goal": "전체 프로젝트 목표와 독자/의사결정자 명시",
  "sources": ["원본1.xlsx", "초안.md"],
  "tasks": [
    {
      "id": "고유작업ID",
      "ai": "루카 | 클로드 | 챗GPT",
      "review_by": "만든 AI와 다른 AI (생략 시 자동 배정)",
      "do": "구체적인 제작 지시사항",
      "criteria": [
        "예/아니오로 판정 가능한 객관적 합격 기준 1",
        "예/아니오로 판정 가능한 객관적 합격 기준 2"
      ],
      "inputs": ["원본1.xlsx", "선행작업결과.md"],
      "output": "결과파일명.확장자",
      "web": false,
      "aside_research": "Aside 브라우저(Guard 모드) 실시간 웹 조사 프롬프트 (선택)",
      "aside_youtube": "Aside 브라우저 실시간 유튜브 조사 검색어 (선택)"
    }
  ]
}
```

### 주의사항
- `output`은 하위 경로가 없는 순수 파일 이름이어야 한다 (`"분석.md"`, `"발표.pptx"`, `"안내.png"`, `"패치.py"` 등).
- `.png`, `.jpg`, `.jpeg`, `.webp`, `.pptx`, `.xlsx`, `.docx`, `.pdf` 파일 생성은 반드시 `"ai": "챗GPT"`로 지정한다.
- 의료·병원 홍보물 제작 시 환자 후기 창작 금지 및 의료광고 사전심의 대상 여부를 반드시 안내한다.

---

## 3. Aside 브라우저 단독 유틸리티 호출법 (`aside_browser.py`)

회의나 협업 전후에 Aside 브라우저 기능만 단독 호출할 수도 있다:

```powershell
# Aside 상태 점검
python -X utf8 ".agents/skills/ai-room-meeting/scripts/aside_browser.py" doctor

# Aside 장기 메모리 조회 (읽기 전용)
python -X utf8 ".agents/skills/ai-room-meeting/scripts/aside_browser.py" memory "NDB 전략"

# Aside 유튜브 실시간 검색 및 상위 영상 설명 추출 (YOUTUBE_API_KEY 불필요)
python -X utf8 ".agents/skills/ai-room-meeting/scripts/aside_browser.py" youtube "Claude Code Codex multi agent" --out 조사_유튜브.md

# Aside 로그인 기반 웹 조사 (Guard 권한 고정)
python -X utf8 ".agents/skills/ai-room-meeting/scripts/aside_browser.py" research "심평원 최근 7일 공지 요약" --out 조사_심평원.md

# 로컬 HTML 또는 URL의 PC(1280x800)·폰(390x844) 실화면 촬영 및 가로 넘침 검수
python -X utf8 ".agents/skills/ai-room-meeting/scripts/aside_browser.py" snap 완성본.html 결과폴더
```
