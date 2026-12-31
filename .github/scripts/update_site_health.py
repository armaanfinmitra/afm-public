#!/usr/bin/env python3
"""Update reports/site-health.md from the weekly GitHub Action run."""
import datetime
import json
import os
import re
import sys

REPORT = "reports/site-health.md"
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def today_ist():
    return datetime.datetime.now(IST).date().isoformat()


def parse_lychee(text):
    if not text:
        return None, None
    total = err = None
    for line in text.splitlines():
        low = line.lower()
        if "http" in low or "\u2717" in line or "[error]" in low:
            continue
        nums = re.findall(r"\d+", line)
        if not nums:
            continue
        if "total" in low and total is None:
            total = int(nums[-1])
        if "error" in low and err is None:
            err = int(nums[-1])
    if err is None:
        err = len(re.findall(r"^\s*\[ERROR\]", text, re.M)) or text.count("\u2717")
    return total, err


def parse_lighthouse(raw):
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except Exception:
        return []
    if isinstance(data, dict):
        data = data.get("results") or data.get("manifest") or []
    out = []
    for item in data:
        if not isinstance(item, dict):
            continue
        url = item.get("url") or item.get("requestedUrl") or ""
        s = item.get("summary") or {}

        def pct(key):
            v = s.get(key)
            return str(round(v * 100)) if isinstance(v, (int, float)) else "-"

        out.append((url, pct("performance"), pct("accessibility"),
                    pct("best-practices"), pct("seo")))
    return out


def replace_row(text, label, new_row):
    pat = re.compile(r"^\|\s*" + re.escape(label) + r"\s*\|.*$", re.M)
    if pat.search(text):
        return pat.sub(new_row, text, count=1)
    return text.replace("\n## Fix list", "\n" + new_row + "\n\n## Fix list", 1)


def drop_fix_items(text, words):
    lines = text.split("\n")
    out, in_fix, n = [], False, 0
    for line in lines:
        if line.strip() == "## Fix list":
            in_fix = True
            out.append(line)
            continue
        if in_fix and line.startswith("## "):
            in_fix = False
        if in_fix and re.match(r"^\d+\.\s", line):
            if any(w.lower() in line.lower() for w in words):
                continue
            n += 1
            line = re.sub(r"^\d+\.", f"{n}.", line)
        out.append(line)
    return "\n".join(out)


def main():
    if not os.path.exists(REPORT):
        print("report not found:", REPORT)
        return 1
    text = open(REPORT, encoding="utf-8").read()
    date = today_ist()

    lychee_text = os.environ.get("LYCHEE_OUT", "")
    if not lychee_text and os.path.exists("lychee/out.md"):
        lychee_text = open("lychee/out.md", encoding="utf-8", errors="ignore").read()
    total, err = parse_lychee(lychee_text)
    if err is None:
        links_row = f"| Broken internal links | not measured | lychee run on {date} gave no output |"
    elif total:
        links_row = f"| Broken internal links | {err} of {total} | lychee, {date} |"
    else:
        links_row = f"| Broken internal links | {err} | lychee, {date} |"

    lh = parse_lighthouse(os.environ.get("LH_MANIFEST", ""))
    if lh:
        parts = []
        for url, perf, a11y, bp, seo in lh:
            page = url.rstrip("/").split("/")[-1] or "home"
            parts.append(f"{page}: perf {perf}, a11y {a11y}, SEO {seo}")
        cwv_row = f"| Core Web Vitals | mobile | " + " · ".join(parts) + f" — Lighthouse CI, {date} |"
    else:
        cwv_row = f"| Core Web Vitals | not measured | Lighthouse CI gave no manifest on {date} |"

    text = replace_row(text, "Core Web Vitals", cwv_row)
    text = replace_row(text, "Broken internal links", links_row)
    text = re.sub(r"^last_updated:.*$", f"last_updated: {date}", text, count=1, flags=re.M)

    drop = []
    if lh:
        drop.append("Lighthouse")
    if err is not None:
        drop.append("broken link")
    if drop:
        text = drop_fix_items(text, drop)

    open(REPORT, "w", encoding="utf-8").write(text)
    print("updated", REPORT, "->", date)
    print(cwv_row)
    print(links_row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
