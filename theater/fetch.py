"""Read recent public commits from the GitHub API into data.json. Standard library only."""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
API = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
FLOORS, REPLAY = 3, 3

PREFIX = {
    "docs": "docs", "fix": "fix", "perf": "fix", "refactor": "fix", "style": "fix", "test": "fix", "revert": "fix",
    "feat": "build", "chore": "build", "build": "ship", "ci": "ship", "release": "ship", "deploy": "ship",
}
WORDS = [
    ("docs", r"docs?|document|documented|readme|record|clarify|wiki|walkthrough|guide|문서|기록|정리"),
    ("fix", r"fix|fixes|fixed|optimi[sz]e|refactor|repair|correct|hotfix|verify|test|수정|고침|버그|개선|최적화|점검"),
    ("ship", r"publish|publication|release|deploy|ship|launch|배포|출시|공개"),
    ("build", r"add|init|initial|initialize|implement|integrate|create|apply|추가|구현|생성|초기"),
]


def classify(message):
    """Sort a commit message into build, fix, docs or ship. Prefix first, then the first word, then the rest."""
    m = re.match(r"(\w+)(\([^)]*\))?!?:", message)
    if m and m.group(1).lower() in PREFIX:
        return PREFIX[m.group(1).lower()]
    first = (message.split() or [""])[0]
    for text in (first, message):
        for kind, pat in WORDS:
            if re.search(rf"(?<![a-z])(?:{pat})(?![a-z])", text.lower()):
                return kind
    return "build"


def get(path):
    req = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "server-room-theater"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r), r.headers


def total(path):
    """Ask for one per page, so the last page number is the total."""
    body, head = get(path + "?per_page=1")
    m = re.search(r'[?&]page=(\d+)>; rel="last"', head.get("Link") or "")
    return int(m.group(1)) if m else len(body)


def is_bot(c):
    who = (c.get("author") or {}).get("login") or c["commit"]["author"]["name"]
    return who.endswith("[bot]")


def main():
    cfg = json.loads((HERE / "config.json").read_text("utf-8"))
    tz = timezone(timedelta(hours=cfg["timezone_hours"]))
    now = datetime.now(tz)
    owner = cfg["owner"]
    repos, _ = get(f"/users/{owner}/repos?per_page=100&type=owner&sort=pushed")
    skip = {x.lower() for x in cfg["exclude"]}
    repos = [r for r in repos if not (r["private"] or r["fork"] or r["archived"] or r["size"] == 0)
             and r["name"].lower() not in skip]
    lanes, recent, commits = [], {"build": 0, "fix": 0, "docs": 0, "ship": 0}, 0
    since = (now - timedelta(days=30)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in repos:
        base = f"/repos/{owner}/{r['name']}/commits"
        commits += total(base)
        month, _ = get(f"{base}?since={since}&per_page=100")
        for c in month:
            if not is_bot(c):
                recent[classify(c["commit"]["message"].splitlines()[0])] += 1
    count = len(repos)
    order = {n.lower(): i for i, n in enumerate(cfg["repos"])}
    if order:
        repos = sorted((r for r in repos if r["name"].lower() in order), key=lambda r: order[r["name"].lower()])
    for r in repos[:FLOORS]:
        base = f"/repos/{owner}/{r['name']}/commits"
        log, _ = get(f"{base}?per_page=20")
        last = []
        for c in [c for c in log if not is_bot(c)][:REPLAY]:
            msg = c["commit"]["message"].splitlines()[0].strip()
            when = datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(tz)
            last.append({"sha": c["sha"][:7], "date": when.strftime("%m.%d"), "kind": classify(msg), "message": msg})
        lanes.append({"repo": r["name"], "language": r["language"] or "", "commits": total(base), "replay": last[::-1]})
    data = {"repos": count, "commits": commits, "recent30": recent, "lanes": lanes}
    path = HERE / "data.json"
    old = json.loads(path.read_text("utf-8")) if path.exists() else {}
    stamp = old.pop("updated", None)
    if old == data and "--force" not in sys.argv:
        print("no change")
        return
    data["updated"] = now.strftime("%Y.%m.%d %H:%M ") + cfg["timezone_label"]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print("updated:", stamp, "->", data["updated"])


if __name__ == "__main__":
    main()
