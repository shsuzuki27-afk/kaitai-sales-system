#!/usr/bin/env python3
"""内閣府「国民の祝日」CSV(Shift_JIS)を取得して holidays.json に変換する。

取得元: https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html
CSV   : https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv
GitHub Actions(.github/workflows/update-holidays.yml)から毎月実行される。
"""
import datetime
import json
import pathlib
import re
import sys
import urllib.request

CSV_URL = "https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv"
OUT = pathlib.Path(__file__).resolve().parent.parent / "holidays.json"


def main() -> int:
    req = urllib.request.Request(CSV_URL, headers={"User-Agent": "kaitai-sales-system holiday updater"})
    raw = urllib.request.urlopen(req, timeout=60).read()
    text = raw.decode("cp932")
    holidays = {}
    for line in text.splitlines():
        m = re.match(r"\s*(\d{4})/(\d{1,2})/(\d{1,2})\s*,\s*\"?([^\",]+)\"?", line)
        if m:
            y, mo, d, name = m.groups()
            holidays[f"{int(y):04d}-{int(mo):02d}-{int(d):02d}"] = name.strip()
    if len(holidays) < 100:
        print(f"祝日の件数が少なすぎます({len(holidays)}件)。CSVの形式が変わった可能性があります", file=sys.stderr)
        return 1
    old = {}
    if OUT.exists():
        old = json.loads(OUT.read_text(encoding="utf-8")).get("holidays", {})
    if old == holidays:
        print(f"変更なし({len(holidays)}件)")
        return 0
    years = sorted({k[:4] for k in holidays})
    data = {
        "source": "内閣府「国民の祝日について」syukujitsu.csv",
        "url": CSV_URL,
        "fetchedAt": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d"),
        "years": [years[0], years[-1]],
        "count": len(holidays),
        "holidays": dict(sorted(holidays.items())),
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"更新しました: {len(holidays)}件 ({years[0]}〜{years[-1]}年)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
