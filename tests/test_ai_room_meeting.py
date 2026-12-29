"""모의(Fake) CLI로 /ai-room-meeting (Antigravity LUCA 오케스트레이터 에디션) 전체 엔진을 검증한다.
실제 유료/구독 AI 호출 없이 Windows/크로스플랫폼에서 100% 결정론적으로 동작한다.
실행: python -X utf8 -B .agents/skills/ai-room-meeting/tests/test_ai_room_meeting.py
"""
import json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = (ROOT / "scripts") if (ROOT / "scripts" / "team.py").is_file() else (ROOT / "skills" / "ai-room-meeting" / "scripts")
TEAM_PY = SCRIPTS / "team.py"
MEETING_PY = SCRIPTS / "meeting.py"
sys.path.insert(0, str(SCRIPTS))
import aside_browser, cog_gate, meeting, team

FAKE_PY = r'''import sys, os, json, pathlib, time, re
me = pathlib.Path(sys.argv[1]).name
A = sys.argv[2:]
if me == "agy" and "-p" in A:
    q = A[A.index("-p") + 1]
    if "request.txt" in q and pathlib.Path("request.txt").exists():
        q = pathlib.Path("request.txt").read_text(encoding="utf-8")
elif me in ("codex", "claude"):
    q = sys.stdin.read()
else:
    q = " ".join(A)

if A[:2] in (["login", "--status"], ["auth", "status"], ["login", "status"]) or A[:1] == ["--version"]:
    print("OK logged in v1.0")
    sys.exit(0)

if me == "aside":
    if A[:2] == ["memory", "search"]:
        print(json.dumps([{"path": "user/strategy.md", "snippet": "내실 우선 내부 기준치"}], ensure_ascii=False))
        sys.exit(0)
    if A[:1] == ["exec"]:
        print(json.dumps({"sessionId": "s-1", "answer": "Aside 실시간 웹 조사 결과: 이상 없음"}, ensure_ascii=False))
        sys.exit(0)
    if A[:1] == ["repl"]:
        code = sys.stdin.read()
        if "ASIDE_YT_JSON:" in code:
            payload = [{"title": "멀티 에이전트 실전", "url": "https://www.youtube.com/watch?v=abc", "channel": "AI채널", "meta": "조회수 1만회", "detail": "클로드와 코덱스 협업"}]
            print(json.dumps({"run": {"content": [{"type": "text", "text": "ASIDE_YT_JSON:" + json.dumps(payload, ensure_ascii=False)}], "error": None}}))
            sys.exit(0)
        if "ASIDE_SNAP_JSON:" in code:
            from PIL import Image
            import io, base64
            buf = io.BytesIO(); Image.new("RGB", (16, 16), (20, 60, 120)).save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode()
            rep = [
                {"name": "PC", "width": 1280, "height": 800, "over": 0, "brokenImgs": [], "textLen": 42, "errors": [], "b64": b64},
                {"name": "폰", "width": 390, "height": 844, "over": 0, "brokenImgs": [], "textLen": 42, "errors": [], "b64": b64},
            ]
            print(json.dumps({"run": {"content": [{"type": "text", "text": "ASIDE_SNAP_JSON:" + json.dumps(rep)}], "error": None}}))
            sys.exit(0)

D = pathlib.Path(os.environ["FAKE"])
mode = json.loads((D / "mode.json").read_text(encoding="utf-8"))
is_judge = "독립적으로 감사하는 검수자다" in q
is_ref = "제3자 심판(Arbitrator)이다" in q
is_chair = "이 회의의 의장(오케스트레이터)이다" in q
call_dir = D / "calls"
call_dir.mkdir(exist_ok=True)
(call_dir / f"{time.time_ns()}_{os.getpid()}.json").write_text(
    json.dumps({"ai": me, "judge": is_judge, "ref": is_ref, "chair": is_chair, "q": q, "args": A, "files": sorted(os.listdir("."))}, ensure_ascii=False),
    encoding="utf-8"
)

m = mode.get(me + (":심판" if is_ref else ":검수" if is_judge else ":의장" if is_chair else ""), "")
if m == "hang":
    time.sleep(60)
if m == "fail":
    print("usage limit", file=sys.stderr)
    sys.exit(1)

def emit(s):
    if me == "codex" and "-o" in A:
        pathlib.Path(A[A.index("-o") + 1]).write_text(s, encoding="utf-8")
    else:
        print(s)

if is_chair:
    emit("## 3초 직관 브리핑\n- **추천 행동 (M=1):** 즉시 보완\n- **보류·기각 행동 (M=0):** 성급한 확장\n- **판단 신뢰도 및 근거 요약:** 원본 대조 완료\n\n## 결론\n검증 완료.")
elif is_ref:
    emit({"dismiss": '{"valid":[],"invalid":{"1":"원본과 맞지 않는 지적"}}', "uphold": '{"valid":[1],"invalid":{}}'}.get(m, "판정불가"))
elif is_judge:
    if m == "junk":
        emit("좋습니다")
    elif m == "strict":
        emit('{"must_fix":["항상 문제"],"suggest":[]}')
    elif "틀린숫자" in q.split("[결과물:")[1].split("숫자와 비율")[0]:
        emit('검토 결과:\n```json\n{"must_fix":["틀린숫자를 고칠 것"],"suggest":["문장 다듬기"]}\n```')
    else:
        emit('{"must_fix":[],"suggest":[]}')
else:
    w = re.search(r"현재 폴더에\s*(\S+\.(?:png|pptx))", q)
    if w and m != "nofile":
        if w.group(1).endswith("png"):
            from PIL import Image
            Image.new("RGB", (12, 12)).save(w.group(1))
        else:
            from pptx import Presentation
            p = Presentation()
            p.slides.add_slide(p.slide_layouts[0]).shapes.title.text = "슬라이드제목"
            p.save(w.group(1))
        emit("파일 생성 완료")
    elif "[검수에서 나온 필수 수정]" in q:
        emit("고친 내용")
    elif m == "bad":
        emit("틀린숫자 25%")
    elif m == "fence":
        emit('```json\n{"ok": 1}\n```')
    else:
        emit(f"{me} 정상 분석 의견")
'''


class AiRoomMeetingTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = pathlib.Path(self.t.name)
        self.bin = self.d / "bin"
        self.bin.mkdir(parents=True)
        driver = self.d / "fake_cli.py"
        driver.write_text(FAKE_PY, encoding="utf-8")
        for name in ("agy", "claude", "codex", "aside"):
            if os.name == "nt":
                bat = self.bin / f"{name}.cmd"
                bat.write_text(f'@"{sys.executable}" -X utf8 "{driver}" {name} %*\r\n', encoding="utf-8")
            else:
                sh = self.bin / name
                sh.write_text(f'#!/bin/sh\nexec "{sys.executable}" -X utf8 "{driver}" {name} "$@"\n', encoding="utf-8")
                sh.chmod(0o755)
        (self.d / "원본.csv").write_text("월,매출\n7,100\n", encoding="utf-8")
        self.set_mode()

    def tearDown(self):
        self.t.cleanup()

    def env(self, timeout="6"):
        e = dict(os.environ)
        e["PATH"] = str(self.bin) + os.pathsep + e.get("PATH", "")
        e["FAKE"] = str(self.d)
        e["TEAM_TIMEOUT"] = timeout
        e["MEETING_TIMEOUT"] = timeout
        e["PYTHONUTF8"] = "1"
        return e

    def set_mode(self, **kw):
        (self.d / "mode.json").write_text(json.dumps({k.replace("_", ":"): v for k, v in kw.items()}, ensure_ascii=False), encoding="utf-8")

    def task(self, i="글", ai="루카", out="글.md", **kw):
        return {"id": i, "ai": ai, "do": "핵심 분석 작성", "criteria": ["원본 일치"], "output": out, **kw}

    def run_team(self, tasks, cmd="run", timeout="6", **plan_extra):
        plan_path = self.d / "plan.json"
        plan_path.write_text(json.dumps({"goal": "목표", "sources": ["원본.csv"], "tasks": tasks, **plan_extra}, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(TEAM_PY), cmd, str(plan_path), "--out", str(self.d / "out")],
            capture_output=True, text=True, encoding="utf-8", env=self.env(timeout), timeout=60
        )
        self.assertNotIn("Traceback", r.stderr)
        return r

    def calls(self):
        cdir = self.d / "calls"
        if not cdir.is_dir():
            return []
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(cdir.glob("*.json"))]

    def state(self):
        return json.loads((self.d / "out/진행상태.json").read_text(encoding="utf-8"))

    def test_01_루카_제작_클로드_교차검수_및_제미나이_별칭호환(self):
        r = self.run_team([self.task(ai="제미나이")])  # '제미나이' 별칭도 '루카'로 정규화
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(c["ai"], c["judge"]) for c in self.calls()], [("agy", False), ("claude", True)])
        self.assertEqual(self.state()["글"]["만든 AI"], "루카")
        self.assertEqual(self.state()["글"]["검수 AI"], "클로드")

    def test_02_검수지적_반영_자동수정_및_이전지적_전달(self):
        self.set_mode(agy="bad")
        r = self.run_team([self.task(review_by="챗GPT")])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.d / "out/글.md").read_text(encoding="utf-8"), "고친 내용")
        judges = [c["q"] for c in self.calls() if c["judge"]]
        self.assertNotIn("[지난 검수의 필수 수정]", judges[0])
        self.assertIn("[지난 검수의 필수 수정]\n- 틀린숫자를 고칠 것", judges[1])

    def test_03_제3자_심판_부당지적_기각_및_타당지적_유지(self):
        self.set_mode(claude_검수="strict", codex_심판="dismiss")
        r = self.run_team([self.task(ai="루카", review_by="클로드")])
        self.assertEqual(r.returncode, 0, r.stdout)
        st = self.state()["글"]
        self.assertEqual(st["상태"], "합격")
        self.assertEqual(st["심판"], "챗GPT")
        self.assertIn("원본과 맞지 않는 지적", st["기각된 지적"][0])

        self.set_mode(claude_검수="strict", codex_심판="uphold")
        r2 = self.run_team([self.task(ai="루카", review_by="클로드", do="다시 써라")])
        self.assertEqual(r2.returncode, 1)
        self.assertEqual(self.state()["글"]["상태"], "문제 남음")

    def test_04_제작실패_및_타임아웃시_제3AI_페일오버_자기검수없음(self):
        self.set_mode(agy="fail")
        r = self.run_team([self.task(ai="루카", review_by="클로드")])
        self.assertEqual(r.returncode, 0, r.stdout)
        st = self.state()["글"]
        self.assertEqual(st["만든 AI"], "챗GPT")
        self.assertNotEqual(st["만든 AI"], st["검수 AI"])

    def test_05_Aside_웹조사_유튜브조사_결합_협업제작(self):
        r = self.run_team([self.task(aside_research="심평원 공지", aside_youtube="멀티 에이전트")])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        maker_prompt = self.calls()[0]["q"]
        self.assertIn("Aside 실시간 웹 조사 결과", maker_prompt)
        self.assertIn("멀티 에이전트 실전", maker_prompt)

    def test_06_Aside_화면촬영_snap_및_루카통합본_클로드_챗GPT_동시최종검수(self):
        html_file = self.d / "완성본.html"
        html_file.write_text("<!doctype html><html><body>정상 대시보드</body></html>", encoding="utf-8")
        r_snap = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(TEAM_PY), "snap", str(html_file), "--out", str(self.d / "out")],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=30
        )
        self.assertEqual(r_snap.returncode, 0, r_snap.stdout + r_snap.stderr)
        self.assertTrue((self.d / "out/화면_PC.png").is_file())
        self.assertTrue((self.d / "out/화면_폰.png").is_file())

        # 루카가 통합한 완성본을 기본값(--by 클로드,챗GPT)으로 최종 검수 -> agy는 호출되지 않고 claude+codex만 호출!
        r_rev = subprocess.run(
            [
                sys.executable, "-X", "utf8", "-B", str(TEAM_PY), "review",
                str(html_file), str(self.d / "out/화면_PC.png"), str(self.d / "out/화면_폰.png"),
                "--source", str(self.d / "원본.csv"), "--out", str(self.d / "out")
            ],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=30
        )
        self.assertEqual(r_rev.returncode, 0, r_rev.stdout + r_rev.stderr)
        reviewers = {c["ai"] for c in self.calls() if c["judge"]}
        self.assertEqual(reviewers, {"claude", "codex"})

    def test_07_블라인드_2차검수_및_루카의장_3초브리핑_회의실(self):
        r = subprocess.run(
            [
                sys.executable, "-X", "utf8", "-B", str(MEETING_PY),
                "병원 병상 증설 타당성 검토", str(self.d / "원본.csv"),
                "--aside", "심평원 병상 기준", "--aside-youtube", "병원 경영",
                "--memory", "내실", "--out", str(self.d / "meet_out")
            ],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=60
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        calls = self.calls()
        # 1차 3회 + 2차 3회 + 3차 의장(루카=agy) 1회 = 총 7회
        self.assertEqual(len(calls), 7)
        # 2차 프롬프트에는 실명 대신 <참석자 A>, <참석자 B> 익명 라벨이 들어가야 함
        stage2 = [c["q"] for c in calls[3:6]]
        for q in stage2:
            self.assertIn("<참석자 A>", q)
            self.assertIn("<참석자 B>", q)
        # 3차 의장은 루카(agy)여야 함
        self.assertTrue(calls[-1]["chair"])
        self.assertEqual(calls[-1]["ai"], "agy")
        md_files = list((self.d / "meet_out").glob("회의_*.md"))
        html_files = [p for p in (self.d / "meet_out").glob("회의_*.html") if not p.name.endswith("_워룸.html")]
        war_files = list((self.d / "meet_out").glob("회의_*_워룸.html"))
        self.assertEqual(len(md_files), 1)
        self.assertEqual(len(html_files), 1)
        self.assertEqual(len(war_files), 1)
        rep_html_txt = html_files[0].read_text(encoding="utf-8")
        self.assertIn("4대 AI 에이전트 역할 분담 및 협업 기여 요약", rep_html_txt)
        self.assertIn("약어 및 핵심 용어 설명 (Glossary)", rep_html_txt)
        self.assertIn("핵심 요약 (Executive Summary)", rep_html_txt)
        md_txt = md_files[0].read_text(encoding="utf-8")
        self.assertIn("## 3초 직관 브리핑", md_txt)
        self.assertIn("2차 블라인드 검수 적용", md_txt)

    def test_08_개인정보_차단_및_잘못된_계획_사전거부(self):
        for pii in ("010-1234-5678", "900101-1234567", "doctor@hospital.co.kr", "환자번호 10293"):
            (self.d / "원본.csv").write_text(pii, encoding="utf-8")
            r = self.run_team([self.task()])
            self.assertIn("전송 중단", r.stderr)
        (self.d / "원본.csv").write_text("월,매출\n7,100\n", encoding="utf-8")
        for bad_tasks in (
            [self.task(out="../escape.md")],
            [self.task(ai="루카", review_by="루카")],
            [self.task(ai="클로드", out="poster.png")],
            [self.task("a", out="a.md", inputs=["b.md"]), self.task("b", out="b.md", inputs=["a.md"])],
        ):
            self.assertIn("계획을 고쳐야", self.run_team(bad_tasks).stderr)
        self.assertEqual(self.calls(), [])

    def test_09_Windows_네이티브_PDF_읽기_및_미리보기_생성(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF 미설치")
        pdf_path = self.d / "샘플.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "AI Room Meeting PDF Native Test 12345")
        doc.save(str(pdf_path))
        doc.close()
        extracted = meeting.read(pdf_path)
        self.assertIn("AI Room Meeting PDF Native Test 12345", extracted)
        pngs = team.previews(pdf_path, self.d)
        self.assertEqual(len(pngs), 1)
        self.assertTrue(pngs[0].is_file())

    def test_10_doctor_점검표_및_실호출_ping_정상출력(self):
        r = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(TEAM_PY), "doctor"],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=30
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("루카 오케스트레이터 (agy)", r.stdout)
        self.assertIn("Aside 브라우저 (aside)", r.stdout)

        r_ping = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", str(TEAM_PY), "doctor", "--ping"],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=30
        )
        self.assertEqual(r_ping.returncode, 0, r_ping.stdout + r_ping.stderr)
        self.assertIn("지금 대화 중 (오케스트레이터)", r_ping.stdout)
        self.assertIn("실제로 온 대답", r_ping.stdout)

    def test_11_실시간_협업워룸_live_서버_및_듀얼뷰_리플레이_HTML_검증(self):
        r = subprocess.run(
            [
                sys.executable, "-X", "utf8", "-B", str(MEETING_PY),
                "실시간 협업 시각화 테스트", str(self.d / "원본.csv"),
                "--live", "--open", "none", "--out", str(self.d / "live_out")
            ],
            capture_output=True, text=True, encoding="utf-8", env=self.env(), timeout=60
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("실시간 협업 워룸 생중계 시작: http://127.0.0.1:", r.stdout)
        war_file = next((self.d / "live_out").glob("회의_*_워룸.html"))
        txt = war_file.read_text(encoding="utf-8")
        self.assertIn('class="view-live"', txt)
        self.assertIn("⚡ 해답 중심 보기", txt)
        self.assertIn("🎬 AI 협업 과정 보기", txt)
        self.assertIn("▶ 협업 과정 리플레이", txt)

        rep_file = next(p for p in (self.d / "live_out").glob("회의_*.html") if not p.name.endswith("_워룸.html"))
        self.assertIn("4대 AI 에이전트 × 뉴로심볼릭 이중게이트 협업 아키텍처", rep_file.read_text(encoding="utf-8"))

        # 해답 중심 모드(기본)에서는 HTML이 view-answer로 열리되 6축 협업 이벤트 데이터도 함께 내장됨
        r_ans = self.run_team([self.task()])
        self.assertEqual(r_ans.returncode, 0, r_ans.stdout + r_ans.stderr)
        team_html = (self.d / "out/작업보고.html").read_text(encoding="utf-8")
        self.assertIn('class="view-answer"', team_html)
        self.assertIn("6축 뉴로심볼릭 실시간 협업 토폴로지", team_html)
        self.assertIn("Neurosymbolic Dual-Gate", (self.d / "out/작업보고.md").read_text(encoding="utf-8"))

    def test_12_JEV_Decision2_Ontology_DeepTwin_곱셈공식_및_인식론분리_검증(self):
        # 가상 병원 안건은 ndb_specific=False로 판별되어 내부 고유 수치가 섞이지 않아야 함
        self.assertFalse(cog_gate.is_ndb_specific_context("가상 병원 하반기 실적 검토", ["원본_가상병원.xlsx"]))
        self.assertTrue(cog_gate.is_ndb_specific_context("NDB 외래 대기 개선", ["실적.xlsx"]))

        ing_hr = cog_gate.run_ingress_gate("대상 기관 환자 진료 프로토콜 및 재무 예산 집행", "hospital", ["a.csv"])
        self.assertEqual(ing_hr["fusion"]["final_status"], "human_approval_required")
        self.assertFalse(ing_hr["fusion"]["auto_execute"])

        # 한 축이라도 0이면(예: council_alive < 2 -> AI_Room_Council = 0) 전체 곱셈 신뢰도는 0이어야 함
        ex_zero = cog_gate.run_exit_adjudication("안건", "## 3초 직관 브리핑\n확인 불가", ing_hr, council_alive=1)
        self.assertEqual(ex_zero["axes"]["AI_Room_Council"], 0.0)
        self.assertEqual(ex_zero["multiplicative_product_pct"], 0.0)
        self.assertEqual(ex_zero["balanced_index_100"], 0.0)

        ex_ok = cog_gate.run_exit_adjudication("안건", "## 3초 직관 브리핑\n확인 불가", ing_hr, council_alive=3)
        self.assertGreater(ex_ok["balanced_index_100"], 80.0)
        self.assertEqual(ex_ok["final_gate_status"], "human_approval_required")


if __name__ == "__main__":
    unittest.main()
