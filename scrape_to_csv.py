# Copyright 2026 上架說清楚文案
# SPDX-License-Identifier: Apache-2.0
#
"""公開網頁 -> CSV（Scrapling）。先檢查 robots.txt、限速、只抓公開非個資頁面。
兩種模式：
  表格:  python scrape_to_csv.py table URL --css "table.wikitable" --index 0 --out out.csv
  清單:  python scrape_to_csv.py list URL --item "article.product_pod" \
           --field "書名=h3 a::attr(title)" --field "價格=.price_color::text" \
           --next "li.next a::attr(href)" --pages 3 --out out.csv
CSV 以 UTF-8 with BOM 輸出，Excel 直接開不會亂碼。
"""
import argparse, csv, time, re, urllib.robotparser
from urllib.parse import urlparse, urljoin
from scrapling.fetchers import Fetcher

def robots_ok(url):
    u = urlparse(url); rp = urllib.robotparser.RobotFileParser()
    try:  # 用 Scrapling 抓 robots.txt（urllib 預設 UA 會被部分網站 403，會被誤判成全禁）
        r = Fetcher.get(f"{u.scheme}://{u.netloc}/robots.txt", stealthy_headers=True)
        if r.status != 200: return True  # 沒有 robots.txt 視為未限制
        rp.parse(r.body.decode("utf-8", "ignore").splitlines())
        return rp.can_fetch("*", url)
    except Exception:
        return True  # 讀不到 robots 視為未限制，但仍需人工確認服務條款

def clean(s): return re.sub(r"\[\d+\]|\s+", " ", (s or "")).strip()

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["table", "list"]); ap.add_argument("url")
ap.add_argument("--index", type=int, default=0); ap.add_argument("--css", default="table"); ap.add_argument("--item"); ap.add_argument("--field", action="append", default=[])
ap.add_argument("--next"); ap.add_argument("--pages", type=int, default=1); ap.add_argument("--delay", type=float, default=1.0)
ap.add_argument("--out", default="out.csv")
a = ap.parse_args()
if not robots_ok(a.url): raise SystemExit("robots.txt 不允許，停止。")
rows, url = [], a.url
if a.mode == "table":
    page = Fetcher.get(url, stealthy_headers=True)
    tb = page.css(a.css)[a.index]
    for tr in tb.css("tr"):
        cells = tr.css("th, td")
        row = [clean(c.get_all_text()) for c in cells]
        if any(row): rows.append(row)
else:
    names = [f.split("=", 1)[0] for f in a.field]; sels = [f.split("=", 1)[1] for f in a.field]
    rows.append(names)
    for _ in range(a.pages):
        page = Fetcher.get(url, stealthy_headers=True)
        for it in page.css(a.item):
            rows.append([clean(it.css(s).get() if "::" in s else (it.css(s)[0].get_all_text() if it.css(s) else "")) for s in sels])
        nxt = page.css(a.next).get() if a.next else None
        if not nxt: break
        url = urljoin(url, nxt); time.sleep(a.delay)
with open(a.out, "w", newline="", encoding="utf-8-sig") as f: csv.writer(f).writerows(rows)
print(f"{len(rows)} rows -> {a.out}")
