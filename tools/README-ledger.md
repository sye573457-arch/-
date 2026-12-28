# 📒 SOJE 전매시세판 · 계약 원장 데이터 갱신 안내

사용자가 카톡방 계약 공지 자료를 보내주면, **`ledger-data.json`의 `entries`만 갱신**해서 배포하면 됩니다.

## 파일

| 파일 | 역할 |
|---|---|
| `ledger-data.json` | **원본 데이터** (저장소 루트). 아래 구조 설명 참고 |
| `index.html` | 페이지 본체. `<script type="application/json" id="ledgerSeed">` 안에 `ledger-data.json`과 같은 내용이 들어 있음 (오프라인·미니앱용) |
| `tools/sync_ledger.py` | `ledger-data.json` → `index.html` 주입 + 미니앱 HTML 재생성 스크립트 |

## `ledger-data.json` 구조

```json
{
  "version": 1,
  "revision": "2026-12-28.1",
  "updatedAt": "2026-12-28",
  "reference": { "total": 148, "ga": 124, "jeong": 24, "matchedP": 148,
                 "dong": { "308동": 20 }, "type": { "84A": 60 } },
  "entries": [
    { "id": "L-304-1006", "dong": "304", "ho": "1006", "type": "84C",
      "team": "1본부 6팀", "status": "가계약", "contractDate": "2026-12-14",
      "premium": 2000, "pmemo": "프리미엄", "memo": "" }
  ]
}
```

- **`revision`** — 데이터를 고칠 때마다 올려 주세요(예: `2026-12-29.1`). 브라우저에 남은 이전 편집과 새 배포 데이터가 다르면 관리자 화면에 “새 원장 데이터가 배포되었습니다” 안내가 뜹니다.
- **`entries[]`** — 실제 계약 원장(세대별 1건).
  - `dong` 3자리 동 숫자 (`"304"`), `ho` 4자리 호수 (`"1006"`, `"0101"`처럼 앞자리 0 유지)
  - `type` 타입 (`"84A"`, `"84C"`, `"109B"`, `"135A"` …)
  - `team` 담당 본부·팀 (`"1본부 6팀"`, 선택)
  - `status` `"가계약"` 또는 `"정계약"`
  - `contractDate` `"YYYY-MM-DD"` (없으면 오늘로 표시)
  - `premium` 희망 P(만 원, 숫자 · 음수 가능 · 없으면 `null`)
  - `pmemo` 희망 P 메모 (`"프리미엄"`, `"투자+실거주"`, `"실거주"` …)
  - `memo` 세대 메모(선택)
- **`reference`** — 사진(2026-12-28)에서 확인한 예시 집계. 원장 `entries`가 이보다 적으면 관리자 화면에 “📎 사진 기준 예시 집계 (참고용 · 예시)”로 함께 표시됩니다. 실제 원장이 채워지면 자동으로 숨겨집니다. 더 이상 필요 없으면 `null`로 두세요.

### 층 자동 판별 · 희망 P 기본값

호수의 끝 두 자리를 뺀 숫자가 층입니다(`1006`→10층, `2203`→22층, `0101`→1층).

| 층 | 배지 | 기본 희망 P |
|---|---|---|
| 1~8층 | 저층 | 실거주 · 프리미엄 없음(0만 원) |
| 9~16층 | 중층 | 프리미엄 2,000만 원 |
| 17~25층 | 고층 | 투자+실거주 · 프리미엄 3,000만 원 이상 |

## 갱신 절차

1. `ledger-data.json` 의 `entries` 를 고치고 `revision` · `updatedAt` 을 올립니다.
   - (팁) 관리자 모드 → 📊 전매시세판 → 계약 원장 → **[📤 JSON 복사]** 로 현재 원장 JSON을 받아 그대로 `entries`에 넣어도 됩니다.
   - (팁) 카톡 자료는 관리자 화면의 **[📋 카톡 자료 일괄 붙여넣기]** 에 붙여 미리보기 → 원장에 추가 → JSON 복사 순서로도 등록할 수 있습니다.
2. 저장소 루트(`projects/soje-repo`)에서:

```bash
python3 tools/sync_ledger.py --mini ../../soje-landing/index.html
```

3. 커밋·푸시 (main, gh-pages 둘 다):

```bash
git add ledger-data.json index.html tools/
git commit -m "전매시세판 계약 원장 갱신 (YYYY-MM-DD)"
git push origin main

git checkout gh-pages
git checkout main -- index.html ledger-data.json tools/
git commit -m "전매시세판 계약 원장 갱신 (main 동일)"
git push origin gh-pages
git checkout main
```

4. 미니앱 업데이트:

```bash
mini-app list
mini-app update 2e327da4-809f-4de2-acd4-8d6a3e8757e2 --file soje-landing/index.html --seen <seen>
```

> GitHub Pages(웹)는 페이지가 `ledger-data.json`을 직접 읽으므로, 파일만 푸시해도 다음 방문부터 최신 원장이 반영됩니다. 미니앱은 네트워크가 막혀 있어 `index.html` 안에 심은 `ledgerSeed`를 쓰므로 위 2·4번(재생성 + mini-app update)이 필요합니다.

## 카톡 자료 파싱 규칙 (관리자 화면 · 일괄 붙여넣기)

- 동·호수: `304-1006`, `304.1006`, `304동 1006호`, `304 1006` (동은 3자리, 호는 3~4자리; 앞자리 0은 자동으로 4자리로 채움)
- 타입: `84A`, `84C`, `84D`, `84B`, `109A`, `109B`, `135A`, `135T`, `84E`, `84F`, `845A` 등 (예: `84A타입`, `84㎡A`)
- 본부·팀: `1본부 6팀`, `2본부 3팀`, `1본부`, `6팀`
- 구분: `가계약` / `정계약`(`본계약`도 정계약으로 인식). 구분이 없으면 가계약
- 계약일: `2026-12-14`, `2026.12.14`, `12/28`, `12.28`, `12월 28일`. 없으면 오늘 날짜(연도가 없는 날짜가 60일 넘게 과거면 내년으로 인식)
- 희망 P: `P 2,000`, `P +2,000`, `P -300`, `프리미엄 2,000`, `프리미엄(P) 2,000`
- 메모: `메모: ...` 만 메모로 저장
- 같은 동·호수가 이미 있으면 새 내용으로 갱신(제공된 항목만 덮어씀)
