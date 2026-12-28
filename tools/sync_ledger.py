#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SOJE 전매시세판 · 계약 원장 데이터 반영 도구

ledger-data.json 을 index.html 안의 <script id="ledgerSeed"> 에 주입하고,
필요하면 미니앱용 index.html(영상 data URI 인라인 · MINIAPP=true)도 다시 만듭니다.

사용법 (저장소 루트에서):
  python3 tools/sync_ledger.py
      → ledger-data.json 을 index.html 에 반영

  python3 tools/sync_ledger.py --mini ../../soje-landing/index.html
      → index.html 반영 + 미니앱 HTML 재생성 (기존 미니앱 HTML의 영상 data URI를 그대로 이어받음)

반영 후:
  1) git add ledger-data.json index.html && commit && push (main)
  2) gh-pages 브랜치에도 index.html · ledger-data.json 반영 후 push
  3) mini-app update <미니앱 id> --file ../../soje-landing/index.html --seen <marker>
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "ledger-data.json"
INDEX = ROOT / "index.html"

SEED_RE = re.compile(r'(<script type="application/json" id="ledgerSeed">).*?(</script>)', re.S)
VIDEO_RE = re.compile(r'src="(data:video/mp4;base64,[A-Za-z0-9+/=]+)"')


def load_ledger(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data.get("entries"), list):
        raise SystemExit("ledger-data.json: 'entries' 배열이 필요합니다.")
    return data


def inject_seed(html: str, data: dict) -> str:
    if not SEED_RE.search(html):
        raise SystemExit("index.html 안에 <script id=\"ledgerSeed\"> 태그가 없습니다.")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return SEED_RE.sub(lambda m: m.group(1) + payload + m.group(2), html, count=1)


def build_mini(web_html: str, mini_path: Path) -> None:
    old = mini_path.read_text(encoding="utf-8")
    m = VIDEO_RE.search(old)
    if not m:
        raise SystemExit("기존 미니앱 HTML에서 영상 data URI를 찾지 못했습니다: %s" % mini_path)
    video_uri = m.group(1)
    out = web_html.replace('poster="poster.jpg" src="promo.mp4"',
                           'poster="poster.jpg" src="' + video_uri + '"')
    if video_uri not in out:
        raise SystemExit("index.html의 promo.mp4 video 태그를 찾지 못했습니다.")
    if "var MINIAPP = false;" not in out:
        raise SystemExit("index.html에서 'var MINIAPP = false;' 를 찾지 못했습니다.")
    out = out.replace("var MINIAPP = false;", "var MINIAPP = true;", 1)
    mini_path.write_text(out, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="ledger-data.json → index.html (ledgerSeed) 반영")
    ap.add_argument("--ledger", default=str(LEDGER), help="ledger-data.json 경로")
    ap.add_argument("--index", default=str(INDEX), help="저장소 index.html 경로")
    ap.add_argument("--mini", default="", help="미니앱 HTML 경로 (지정 시 재생성)")
    args = ap.parse_args()

    ledger_path = Path(args.ledger).resolve()
    index_path = Path(args.index).resolve()

    data = load_ledger(ledger_path)
    html = index_path.read_text(encoding="utf-8")
    new_html = inject_seed(html, data)
    index_path.write_text(new_html, encoding="utf-8")
    entries = data.get("entries", [])
    rev = data.get("revision", data.get("updatedAt", ""))
    print("injected ledgerSeed → %s (revision=%s, entries=%d)" % (index_path, rev, len(entries)))

    if args.mini:
        mini_path = Path(args.mini).resolve()
        build_mini(new_html, mini_path)
        print("rebuilt mini-app HTML → %s" % mini_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
