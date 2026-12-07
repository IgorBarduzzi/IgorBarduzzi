#!/usr/bin/env python3
"""
Coleta os dados reais de contribuições diárias da página pública do GitHub
(sem necessidade de token ou GraphQL) e gera data/contributions.json.
Executado diariamente pela GitHub Action .github/workflows/update-profile-cards.yml.
"""
import datetime
import json
import os
import re
import sys

import requests

USERNAME = os.environ.get("GH_PROFILE_USER", "IgorBarduzzi")
URL = f"https://github.com/users/{USERNAME}/contributions"
OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "contributions.json")


def fetch_days():
    resp = requests.get(URL, headers={"User-Agent": "Mozilla/5.0 (profile-readme-bot/1.0)"}, timeout=30)
    resp.raise_for_status()
    html = resp.text

    tooltips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', html, re.S):
        tooltips[m.group(1)] = re.sub(r"<[^>]+>", "", m.group(2)).strip()

    days = []
    for m in re.finditer(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', html):
        tag = m.group(0)
        dm = re.search(r'data-date="([^"]+)"', tag)
        if not dm:
            continue
        date = dm.group(1)
        im = re.search(r'id="([^"]+)"', tag)
        lm = re.search(r'data-level="([^"]+)"', tag)
        tid = im.group(1) if im else ""
        level = int(lm.group(1)) if lm else 0
        txt = tooltips.get(tid, "")
        if re.search(r"no contributions", txt, re.I):
            count = 0
        else:
            cm = re.match(r"(\d+)", txt)
            count = int(cm.group(1)) if cm else 0
        days.append({"date": date, "count": count, "level": level})

    if not days:
        print("Nenhuma célula encontrada no calendário de contribuições.", file=sys.stderr)
        sys.exit(1)

    days.sort(key=lambda d: d["date"])
    return days


def compute_current_streak(days):
    idx = len(days) - 1
    if days[idx]["count"] == 0:
        idx -= 1
    streak = 0
    end_idx = idx
    while idx >= 0 and days[idx]["count"] > 0:
        streak += 1
        idx -= 1
    start_idx = idx + 1
    if streak == 0:
        return 0, None, None
    return streak, days[start_idx]["date"], days[end_idx]["date"]


def compute_longest_streak(days):
    longest = run = 0
    longest_start = longest_end = None
    run_start_idx = None
    for i, d in enumerate(days):
        if d["count"] > 0:
            if run == 0:
                run_start_idx = i
            run += 1
            if run > longest:
                longest = run
                longest_start = days[run_start_idx]["date"]
                longest_end = days[i]["date"]
        else:
            run = 0
    return longest, longest_start, longest_end


def build_data(days):
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    best = max(days, key=lambda d: d["count"])
    cur_len, cur_start, cur_end = compute_current_streak(days)
    long_len, long_start, long_end = compute_longest_streak(days)

    monthly = {}
    for d in days:
        key = d["date"][:7]
        monthly[key] = monthly.get(key, 0) + d["count"]
    monthly_list = [{"month": k, "total": v} for k, v in sorted(monthly.items())]

    return {
        "username": USERNAME,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "range": {"start": days[0]["date"], "end": days[-1]["date"]},
        "total_contributions": total,
        "active_days": active_days,
        "avg_per_active_day": round(total / active_days, 1) if active_days else 0,
        "current_streak": {"length": cur_len, "start": cur_start, "end": cur_end},
        "longest_streak": {"length": long_len, "start": long_start, "end": long_end},
        "best_day": {"date": best["date"], "count": best["count"]},
        "monthly": monthly_list,
        "days": days,
    }


if __name__ == "__main__":
    days = fetch_days()
    data = build_data(days)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(
        f"wrote {OUT_PATH}: {data['total_contributions']} contribuições, "
        f"sequência atual {data['current_streak']['length']}, "
        f"maior sequência {data['longest_streak']['length']}"
    )
