#!/usr/bin/env python3
"""ai-room-meeting-for-antigravity 원클릭 설치 스크립트 (Windows / macOS / Linux).
1) 필수 파이썬 패키지 확인 및 누락분만 설치
2) Antigravity 전역 스킬 폴더(~/.gemini/config/skills/ai-room-meeting)에 설치
3) 선택적으로 지정 워크스페이스(--workspace)에도 복사
4) team.py doctor 실행으로 4대 CLI 및 환경 즉시 검증
"""
import argparse, importlib.util, os, pathlib, shutil, subprocess, sys

if os.name == "nt" and not sys.flags.utf8_mode:
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

ROOT = pathlib.Path(__file__).resolve().parent
SRC_SKILL = ROOT / "skills" / "ai-room-meeting"
PACKAGES = [
    ("openpyxl", "openpyxl"),
    ("markdown", "markdown"),
    ("python-pptx", "pptx"),
    ("python-docx", "docx"),
    ("Pillow", "PIL"),
    ("pymupdf", "fitz"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workspace", type=pathlib.Path, help="추가로 설치할 워크스페이스 루트 경로(선택)")
    ap.add_argument("--skip-pip", action="store_true", help="파이썬 패키지 자동 설치 건너뛰기")
    ap.add_argument("--ping", action="store_true", help="설치 직후 4대 CLI 실호출('연결됨') 시험까지 수행")
    a = ap.parse_args()

    if not SRC_SKILL.is_dir():
        sys.exit(f"스킬 원본 폴더를 찾을 수 없습니다: {SRC_SKILL}")

    if not a.skip_pip:
        missing = [pkg for pkg, mod in PACKAGES if not importlib.util.find_spec(mod)]
        if missing:
            print(f"[1/3] 누락된 파이썬 패키지 설치 중: {', '.join(missing)}")
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=False)
        else:
            print("[1/3] 파이썬 필수 패키지 모두 준비됨")

    global_dst = pathlib.Path.home() / ".gemini" / "config" / "skills" / "ai-room-meeting"
    global_dst.parent.mkdir(parents=True, exist_ok=True)
    if global_dst.exists():
        shutil.rmtree(global_dst)
    shutil.copytree(SRC_SKILL, global_dst)
    print(f"[2/3] Antigravity 전역 스킬 설치 완료 → {global_dst}")

    if a.workspace:
        ws_dst = a.workspace.resolve() / ".agents" / "skills" / "ai-room-meeting"
        ws_dst.parent.mkdir(parents=True, exist_ok=True)
        if ws_dst.exists():
            shutil.rmtree(ws_dst)
        shutil.copytree(SRC_SKILL, ws_dst)
        print(f"      워크스페이스 스킬 설치 완료 → {ws_dst}")

    print("[3/3] 환경 및 4대 CLI 준비 상태 점검 (doctor)\n")
    cmd = [sys.executable, "-X", "utf8", str(global_dst / "scripts" / "team.py"), "doctor"]
    if a.ping:
        cmd.append("--ping")
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
