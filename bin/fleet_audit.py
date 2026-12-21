#!/usr/bin/env python3
"""
ghskill fleet-audit: Read-only 155+ GitHub Repo Governance Engine
Audits user + org repos, scores health (0-100 / A-F), classifies P1-P5,
writes local JSON/MD reports, and optionally triggers n8n/Notion/@AzGem_Bot digest.
Never deletes or archives repos automatically (human-approval gate enforced).
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.request
from collections import Counter
from pathlib import Path

OUT_DIR = Path.home() / ".local" / "share" / "ghskill"
TEST_RE = re.compile(r"(^|[-_])(test|demo|tmp|temp|scratch|sandbox|sample|playground|experiment|trial|dummy)([-_]|$)", re.I)
FIELDS = "name,nameWithOwner,description,isPrivate,isFork,isArchived,isTemplate,stargazerCount,forkCount,diskUsage,primaryLanguage,createdAt,pushedAt,url,visibility"


def fetch_repos(owner=None):
    cmd = ["gh", "repo", "list"]
    if owner:
        cmd.append(owner)
    cmd.extend(["--limit", "500", "--json", FIELDS])
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0:
        raise RuntimeError(f"gh repo list failed ({owner or 'user'}): {res.stderr.strip()}")
    return json.loads(res.stdout)


def analyze(repos):
    now = datetime.datetime.now(datetime.timezone.utc)
    out = []
    for r in repos:
        name = r["name"]
        stars = r.get("stargazerCount") or 0
        forks = r.get("forkCount") or 0
        disk = r.get("diskUsage") or 0
        is_fork = bool(r.get("isFork"))
        is_arch = bool(r.get("isArchived"))
        desc = (r.get("description") or "").strip()
        created_dt = datetime.datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00"))
        pushed_s = r.get("pushedAt") or r["createdAt"]
        pushed_dt = datetime.datetime.fromisoformat(pushed_s.replace("Z", "+00:00"))
        days = max(0, (now - pushed_dt).days)
        lifespan_h = max(0.0, (pushed_dt - created_dt).total_seconds() / 3600.0)
        one_shot = lifespan_h < 24.0

        score = 0
        score += 25 if days <= 14 else (18 if days <= 30 else (10 if days <= 60 else (4 if days <= 120 else 0)))
        score += 20 if lifespan_h >= 168 else (10 if lifespan_h >= 24 else 0)
        if is_fork and one_shot:
            score -= 10
        score += -25 if disk == 0 else (20 if disk >= 500 else (12 if disk >= 50 else 5))
        if desc:
            score += 10
        score += 20 if stars >= 10 else (15 if stars >= 3 else (10 if stars >= 1 else 0))
        if forks >= 1:
            score += 5
        score = max(0, min(100, score))
        grade = "A" if score >= 75 else ("B" if score >= 55 else ("C" if score >= 35 else ("D" if score >= 20 else "F")))

        if is_arch:
            prio = "P5_ARCHIVED"
        elif disk == 0 or (is_fork and stars == 0 and (one_shot or days > 30)) or (TEST_RE.search(name) and stars == 0 and days > 30) or (one_shot and stars == 0 and disk < 50 and days > 30) or grade == "F":
            prio = "P1_DELETE"
        elif grade == "D" or (days > 60 and stars == 0) or (one_shot and stars == 0 and days > 30):
            prio = "P2_ARCHIVE"
        elif grade == "C" or (days > 30 and stars == 0):
            prio = "P3_REVIEW"
        else:
            prio = "P4_KEEP"

        out.append({
            "repo": r["nameWithOwner"],
            "url": r["url"],
            "vis": r.get("visibility") or ("PRIVATE" if r.get("isPrivate") else "PUBLIC"),
            "stars": stars,
            "disk_kb": disk,
            "days_inactive": days,
            "score": score,
            "grade": grade,
            "priority": prio,
            "has_desc": bool(desc),
            "is_fork": is_fork,
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notify", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--security", action="store_true")
    args = ap.parse_args()

    seen = {}
    for r in fetch_repos(None) + fetch_repos("az-consultants-org"):
        seen[r["nameWithOwner"]] = r
    results = analyze(list(seen.values()))
    counts = Counter(x["priority"] for x in results)
    grades = Counter(x["grade"] for x in results)

    summary = {
        "audited_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_repos": len(results),
        "priorities": dict(counts),
        "grades": dict(grades),
        "p1_candidates": [x for x in results if x["priority"] == "P1_DELETE"],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / "fleet_audit_latest.json"
    json_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    payload = {
        "status": "OK",
        "total_repos": summary["total_repos"],
        "priorities": summary["priorities"],
        "grades": summary["grades"],
        "report_path": str(json_path),
    }
    if args.security:
        payload["security_hygiene"] = {
            "public_repos": sum(1 for x in results if x["vis"] == "PUBLIC"),
            "private_repos": sum(1 for x in results if x["vis"] == "PRIVATE"),
            "missing_description": sum(1 for x in results if not x["has_desc"]),
            "public_missing_description": sum(1 for x in results if x["vis"] == "PUBLIC" and not x["has_desc"]),
            "forks_total": sum(1 for x in results if x["is_fork"]),
            "zero_kb_repos": sum(1 for x in results if x["disk_kb"] == 0),
        }
    print(json.dumps(payload, indent=2))

    if args.notify and not args.dry_run:
        webhook = os.environ.get("N8N_FLEET_WEBHOOK_URL", "").strip()
        if webhook:
            try:
                req = urllib.request.Request(
                    webhook,
                    data=json.dumps(summary).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    print(f"n8n webhook notified: HTTP {resp.status}")
            except Exception as exc:
                print(f"n8n webhook notify skipped (fail-open): {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
