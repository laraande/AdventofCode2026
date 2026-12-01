#!/usr/bin/env python3
"""Rewrite the README progress table from the AoC private leaderboard.

Stars per day come from the leaderboard JSON (the source of truth). A language
column only gets a star for a part if that language's partN() function has been
changed from the stub in templates/, so an untouched starter file shows as empty.

Usage:
    python3 scripts/progress.py            # fetch (cached 15 min) and update README
    python3 scripts/progress.py --json F   # use a saved leaderboard JSON instead
    python3 scripts/progress.py --dry-run  # print the table, don't touch README
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YEAR = 2026
DEFAULT_BOARD = "4775749"
CACHE = ROOT / ".cache" / "leaderboard.json"
CACHE_TTL = 15 * 60  # AoC asks that leaderboard JSON be fetched at most every 15 min
START, END = "<!-- progress:start -->", "<!-- progress:end -->"
UA = "github.com/laraande/AdventofCode2026 (make progress)"


def load_env() -> dict[str, str]:
    env = {}
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith("AOC_")})
    return env


def fetch_leaderboard(env: dict[str, str]) -> dict:
    if CACHE.exists() and time.time() - CACHE.stat().st_mtime < CACHE_TTL:
        return json.loads(CACHE.read_text())
    session = env.get("AOC_SESSION")
    if not session or session.startswith("paste-"):
        sys.exit("missing AOC_SESSION: cp .env.example .env and add your session cookie")
    board = env.get("AOC_LEADERBOARD", DEFAULT_BOARD)
    url = f"https://adventofcode.com/{YEAR}/leaderboard/private/view/{board}.json"
    req = urllib.request.Request(url, headers={"Cookie": f"session={session}", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode()
    if body.lstrip().startswith("<"):
        sys.exit("got HTML instead of JSON - session cookie is probably expired")
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(body)
    return json.loads(body)


def my_stars(board: dict, env: dict[str, str]) -> dict[int, int]:
    """Return {day: stars} for you (AOC_USER_ID, else the board owner)."""
    me = str(env.get("AOC_USER_ID") or board.get("owner_id"))
    member = board.get("members", {}).get(me)
    if member is None:
        sys.exit(f"member {me} not on leaderboard; set AOC_USER_ID in .env")
    return {int(d): len(parts) for d, parts in member.get("completion_day_level", {}).items()}


# --- did this language actually implement partN? ---------------------------

def py_bodies(src: str) -> dict[str, str]:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return {}
    return {
        n.name: ast.dump(ast.Module(body=n.body, type_ignores=[]))
        for n in tree.body
        if isinstance(n, ast.FunctionDef) and n.name in ("part1", "part2")
    }


def go_bodies(src: str) -> dict[str, str]:
    out = {}
    for name in ("part1", "part2"):
        m = re.search(rf"func\s+{name}\s*\(", src)
        if not m:
            continue
        i = src.find("{", m.end())
        depth, j = 0, i
        while j < len(src):
            depth += {"{": 1, "}": -1}.get(src[j], 0)
            if depth == 0:
                break
            j += 1
        out[name] = re.sub(r"\s+", "", src[i : j + 1])
    return out


LANGS = {
    # name: (solution path for day, template path, body extractor)
    "Python": (lambda d: ROOT / f"python/day{d:02d}.py", ROOT / "templates/day.py", py_bodies),
    "Go": (lambda d: ROOT / f"go/day{d:02d}/main.go", ROOT / "templates/main.go", go_bodies),
}


def lang_parts(lang: str, day: int) -> set[int]:
    """Which parts (1, 2) this language's file has changed from the template."""
    path_for, template, bodies = LANGS[lang]
    path = path_for(day)
    if not path.exists():
        return set()
    stub = bodies(template.read_text())
    mine = bodies(path.read_text())
    return {p for p in (1, 2) if f"part{p}" in mine and mine[f"part{p}"] != stub.get(f"part{p}")}


# --- render -----------------------------------------------------------------

def cell(stars: int, parts: set[int], link: str) -> str:
    # Part 2 can't be solved before part 1, so credit parts in order.
    n = 0
    for p in (1, 2):
        if p <= stars and p in parts:
            n = p
        else:
            break
    return f"[{'⭐' * n}]({link})" if n else ""


def render(stars: dict[int, int]) -> str:
    days = set(stars)
    for lang, (path_for, _, _) in LANGS.items():
        days |= {d for d in range(1, 26) if path_for(d).exists()}
    total = sum(stars.values())
    rows = [
        f"**Stars: {total}** · updated {time.strftime('%Y-%m-%d')} via `make progress`",
        "",
        "| Day | Stars | " + " | ".join(LANGS) + " |",
        "|----:|:-----:|" + "|".join(":--:" for _ in LANGS) + "|",
    ]
    for d in sorted(days):
        s = stars.get(d, 0)
        cells = []
        for lang, (path_for, _, _) in LANGS.items():
            rel = path_for(d).relative_to(ROOT).as_posix()
            cells.append(cell(s, lang_parts(lang, d), rel))
        rows.append(
            f"| [{d}](https://adventofcode.com/{YEAR}/day/{d}) | {'⭐' * s} | " + " | ".join(cells) + " |"
        )
    return "\n".join(rows)


def update_readme(table: str) -> bool:
    path = ROOT / "README.md"
    text = path.read_text()
    block = f"{START}\n{table}\n{END}"
    if START in text and END in text:
        new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    else:
        # First run: replace the original hand-written table (or append if none).
        m = re.search(r"^\|\s*Day\s*\|.*?(?=^\s*$|\Z)", text, flags=re.S | re.M)
        if m:
            new = text[: m.start()] + block + "\n" + text[m.end():].lstrip("\n")
        else:
            new = text.rstrip() + "\n\n## Progress\n\n" + block + "\n"
    if new == text:
        return False
    path.write_text(new)
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", type=Path, help="read leaderboard JSON from a file instead of fetching")
    ap.add_argument("--dry-run", action="store_true", help="print the table without writing README")
    args = ap.parse_args()

    env = load_env()
    board = json.loads(args.json.read_text()) if args.json else fetch_leaderboard(env)
    table = render(my_stars(board, env))
    if args.dry_run:
        print(table)
    else:
        print("README.md updated" if update_readme(table) else "README.md already up to date")


if __name__ == "__main__":
    main()
