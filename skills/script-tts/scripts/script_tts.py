#!/usr/bin/env python3
"""script-tts — 한국어 스크립트(대본)를 음성 파일(MP3)로 변환

엔진: edge-tts (Microsoft Edge 온라인 신경망 음성, API 키 불필요, 인터넷 연결 필요)

사용 예
  python script_tts.py 발표대본.md
  python script_tts.py 발표대본.md --voice 인준 --rate +10% --srt
  python script_tts.py 발표대본.md --split          # 슬라이드(구분선 · 제목)별 파일
  python script_tts.py --text "안녕하세요" --out 인사.mp3
  python script_tts.py 발표대본.md --dry-run        # 읽을 문장만 미리 보기(변환 없음)
  python script_tts.py --list-voices                # 한국어 음성 목록
"""

from __future__ import annotations

import argparse
import asyncio
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

VOICE_ALIASES = {
    "선희": "ko-KR-SunHiNeural",
    "sunhi": "ko-KR-SunHiNeural",
    "인준": "ko-KR-InJoonNeural",
    "injoon": "ko-KR-InJoonNeural",
    "현수": "ko-KR-HyunsuMultilingualNeural",
    "hyunsu": "ko-KR-HyunsuMultilingualNeural",
}
DEFAULT_VOICE = "ko-KR-SunHiNeural"
SUPPORTED_EXT = {".txt", ".md", ".markdown", ".srt"}


# ---------------------------------------------------------------- 텍스트 정리

def clean_markdown(text: str, drop_brackets: bool, read_headings: bool = False) -> str:
    """마크다운 · 표 · 링크 기호를 걷어 읽을 문장만 남김"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"```.*?```", "", text, flags=re.S)          # 코드 블록
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)         # HTML 주석
    text = re.sub(r"<[^>\n]+>", "", text)                      # HTML 태그
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)           # 이미지
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)       # 링크 → 글자만
    text = re.sub(r"https?://\S+", "", text)                   # 맨 URL
    if drop_brackets:
        text = re.sub(r"\[[^\]\n]*\]", "", text)               # [클릭] 같은 진행 신호

    out = []
    for line in text.split("\n"):
        s = line.strip()
        if re.fullmatch(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?", s):
            continue                                           # 표 구분선
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|") if c.strip()]
            s = ", ".join(cells)
        if re.match(r"^#{1,6}\s", s):
            if not read_headings:
                continue                                       # 제목(장표 이름)은 기본 미낭독
            s = re.sub(r"^#{1,6}\s*", "", s)
        s = re.sub(r"^>\s?", "", s)                            # 인용
        s = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)              # 목록 기호
        s = re.sub(r"(\*\*|__|\*|_|~~|`)", "", s)              # 강조 · 코드 기호
        out.append(s)
    text = "\n".join(out)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def strip_srt(text: str) -> str:
    """자막 파일에서 번호 · 시간 줄을 빼고 대사만 남김"""
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.isdigit() or "-->" in s:
            continue
        lines.append(s)
    return "\n".join(lines)


def load_dict(path: Path) -> list[tuple[str, str]]:
    """발음 사전(TSV: 원문<TAB>읽기) — 긴 낱말부터 적용"""
    pairs = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#") or "\t" not in raw:
            continue
        src, dst = raw.split("\t", 1)
        if src.strip():
            pairs.append((src.strip(), dst.strip()))
    return sorted(pairs, key=lambda p: len(p[0]), reverse=True)


def apply_dict(text: str, pairs: list[tuple[str, str]]) -> str:
    for src, dst in pairs:
        if re.fullmatch(r"[A-Za-z0-9.+/&-]+", src):
            # 영문 약어는 다른 영단어 안에 든 경우 제외(MAIL 안의 AI 등)
            pat = r"(?<![A-Za-z0-9])" + re.escape(src) + r"(?![A-Za-z0-9])"
            text = re.sub(pat, dst, text)
        else:
            text = text.replace(src, dst)
    return text


def split_segments(raw: str) -> list[tuple[str, str]]:
    """구분선(---) 또는 마크다운 제목(#)마다 나눔 → [(제목, 본문)]"""
    segs: list[tuple[str, list[str]]] = []
    title, buf = "", []
    for line in raw.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        is_rule = re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", s) is not None
        is_head = re.match(r"^#{1,6}\s+\S", s) is not None
        if is_rule or is_head:
            if "".join(buf).strip():
                segs.append((title, buf))
            title = re.sub(r"^#{1,6}\s+", "", s) if is_head else ""
            buf = [line] if is_head else []
        else:
            buf.append(line)
    if "".join(buf).strip():
        segs.append((title, buf))
    return [(t, "\n".join(b)) for t, b in segs]


# ---------------------------------------------------------------- 옵션 정규화

def resolve_voice(v: str) -> str:
    return VOICE_ALIASES.get(v.strip().lower(), VOICE_ALIASES.get(v.strip(), v.strip()))


def norm_signed(v: str, unit: str) -> str:
    """'10%' · '10' → '+10%', '-5Hz' 유지 — edge-tts 형식(+N% / -N% · +NHz)"""
    s = v.strip().replace(" ", "")
    if not s.endswith(unit):
        s += unit
    if not s.startswith(("+", "-")):
        s = "+" + s
    if not re.fullmatch(r"[+-]\d+" + re.escape(unit), s):
        raise SystemExit(f"[오류] 값 형식 확인 필요: {v} (예 +10{unit} · -5{unit})")
    return s


def safe_name(s: str, limit: int = 24) -> str:
    s = re.sub(r'[\\/:*?"<>|\s]+', "_", s).strip("_.")
    return s[:limit]


# ---------------------------------------------------------------- 변환

async def synth(text: str, out_mp3: Path, voice: str, rate: str, pitch: str,
                volume: str, srt: bool) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume,
                                boundary="SentenceBoundary")
    sub = edge_tts.SubMaker() if srt else None
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif sub is not None and chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                sub.feed(chunk)
    if sub is not None:
        out_mp3.with_suffix(".srt").write_text(sub.get_srt(), encoding="utf-8")


async def list_ko_voices() -> None:
    import edge_tts

    voices = await edge_tts.list_voices()
    for v in voices:
        if v.get("Locale", "").startswith("ko-"):
            print(f'{v["ShortName"]}\t{v.get("Gender", "")}')


def main() -> int:
    ap = argparse.ArgumentParser(description="한국어 스크립트 → 음성 파일(MP3)")
    ap.add_argument("input", nargs="?", help="스크립트 파일(.txt · .md · .srt)")
    ap.add_argument("--text", help="파일 대신 직접 넣을 문장")
    ap.add_argument("--voice", default=DEFAULT_VOICE, help="선희(기본) · 인준 · 현수 · 또는 edge-tts 음성 이름")
    ap.add_argument("--rate", default="+0%", help="속도 예 +10%% · -10%%")
    ap.add_argument("--pitch", default="+0Hz", help="높낮이 예 +5Hz · -5Hz")
    ap.add_argument("--volume", default="+0%", help="음량 예 +10%%")
    ap.add_argument("--out", help="저장 경로(.mp3). 기본 = 입력 파일 옆 같은 이름")
    ap.add_argument("--split", action="store_true", help="구분선(---) · 제목(#)마다 파일 나누기")
    ap.add_argument("--srt", action="store_true", help="문장 단위 자막(.srt) 함께 저장")
    ap.add_argument("--dict", help="발음 사전 TSV(원문<TAB>읽기)")
    ap.add_argument("--keep-brackets", action="store_true", help="[클릭] 같은 대괄호 진행 신호도 읽기")
    ap.add_argument("--read-headings", action="store_true", help="마크다운 제목(#) 줄도 읽기")
    ap.add_argument("--dry-run", action="store_true", help="읽을 문장만 출력, 변환 안 함")
    ap.add_argument("--list-voices", action="store_true", help="한국어 음성 목록")
    a = ap.parse_args()

    try:
        import edge_tts  # noqa: F401
    except ImportError:
        if not a.dry_run:
            print("[오류] edge-tts 미설치 — 설치: python -m pip install edge-tts", file=sys.stderr)
            return 2

    if a.list_voices:
        asyncio.run(list_ko_voices())
        return 0

    if not a.input and not a.text:
        ap.error("스크립트 파일 또는 --text 필요")

    if a.text:
        raw = a.text
        base = Path(a.out) if a.out else Path.cwd() / "tts-output.mp3"
    else:
        src = Path(a.input)
        if not src.is_file():
            print(f"[오류] 파일 없음: {src}", file=sys.stderr)
            return 2
        if src.suffix.lower() not in SUPPORTED_EXT:
            print(f"[오류] 지원 형식 .txt · .md · .srt — {src.suffix} 은 텍스트로 먼저 추출 필요", file=sys.stderr)
            return 2
        raw = src.read_text(encoding="utf-8-sig")
        if src.suffix.lower() == ".srt":
            raw = strip_srt(raw)
        base = Path(a.out) if a.out else src.with_suffix(".mp3")
    if base.suffix.lower() != ".mp3":
        base = base.with_suffix(".mp3")

    voice = resolve_voice(a.voice)
    rate, volume = norm_signed(a.rate, "%"), norm_signed(a.volume, "%")
    pitch = norm_signed(a.pitch, "Hz")
    pairs = load_dict(Path(a.dict)) if a.dict else []

    if a.split:
        segs = split_segments(raw)
    else:
        segs = [("", raw)]

    jobs = []
    for i, (title, body) in enumerate(segs, 1):
        text = apply_dict(clean_markdown(body, drop_brackets=not a.keep_brackets,
                                         read_headings=a.read_headings), pairs)
        if not text:
            continue
        if a.split:
            tag = f"_{i:02d}" + (f"_{safe_name(title)}" if title else "")
            out = base.with_name(base.stem + tag + ".mp3")
        else:
            out = base
        jobs.append((out, text))

    if not jobs:
        print("[오류] 읽을 문장 없음", file=sys.stderr)
        return 2

    print(f"음성 {voice} · 속도 {rate} · 높낮이 {pitch} · 음량 {volume} · 파일 {len(jobs)}개")
    for out, text in jobs:
        if a.dry_run:
            print(f"\n=== {out.name} ({len(text)}자) ===\n{text}")
            continue
        try:
            asyncio.run(synth(text, out, voice, rate, pitch, volume, a.srt))
        except Exception as e:  # 네트워크 · 서비스 오류
            print(f"[오류] {out.name} 변환 실패 — {type(e).__name__}: {e}", file=sys.stderr)
            print("        인터넷 연결 · 사내 방화벽 · 음성 이름 확인 필요", file=sys.stderr)
            return 1
        kb = out.stat().st_size // 1024
        print(f"저장 {out} ({kb}KB)" + (" + .srt" if a.srt else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
