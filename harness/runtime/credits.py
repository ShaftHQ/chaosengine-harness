#!/usr/bin/env python3
"""Issue opener, commenter, and PR co-author attribution (#709)."""
from __future__ import annotations

import argparse
import json
import subprocess  # nosec B404
from pathlib import Path
from typing import Any

DEFAULT_REPO = "ShaftHQ/chaosengine-harness"
KNOWN_BOT_LOGINS = frozenset({"github-actions", "dependabot", "renovate", "copilot-swe-agent", "codecov", "coderabbitai"})


def noreply_email(login: str, user_id: int | str) -> str:
    c, u = login.strip(), str(user_id).strip()
    return f"{u}+{c}@users.noreply.github.com" if u.isdigit() else f"{c}@users.noreply.github.com"


def is_bot_account(login: str, user_type: str = "") -> bool:
    low = login.strip().casefold()
    return not low or low.endswith("[bot]") or user_type.casefold() == "bot" or low in KNOWN_BOT_LOGINS


def repo_root_from(start: Path | None = None) -> Path:
    here = (start or Path(__file__).resolve()).resolve()
    return next((p for p in (here, *here.parents) if (p / ".github").is_dir() and ((p / "harness").is_dir() or (p / "AGENTS.md").is_file())), Path.cwd())


def load_contributor_aliases(root: Path) -> dict[str, Any]:
    p = root / ".github/contributor-aliases.json"
    try:
        doc = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        return doc if isinstance(doc, dict) else {"issueAliases": {}, "userOverrides": {}}
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {"issueAliases": {}, "userOverrides": {}}


def gh_json(args: list[str], *, runner=None) -> Any:
    res = (runner or subprocess.run)(["gh", *args], capture_output=True, text=True, check=False)  # nosec B603
    if res.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {(res.stderr or res.stdout).strip()}")
    return json.loads(res.stdout or "null")


def collect_issue_credits(repo: str, issue_numbers: list[int], *, root: Path | None = None, runner=None, offline_only: bool = False) -> dict[str, Any]:
    aliases = load_contributor_aliases(repo_root_from(root))
    ia, ov = aliases.get("issueAliases") or {}, aliases.get("userOverrides") or {}
    by_login: dict[str, dict[str, Any]] = {}

    def rec(login: str, role: str, issue: int, uid: Any = None, name: str = "", ut: str = "") -> None:
        cl = login.strip()
        if not cl or is_bot_account(cl, ut):
            return
        e = by_login.setdefault(cl.casefold(), {"login": cl, "id": uid, "name": name, "issues": set(), "roles": set()})
        e["id"], e["name"] = e["id"] or uid, e["name"] or name
        e["issues"].add(issue)
        e["roles"].add(role)

    nums = sorted({int(n) for n in issue_numbers if int(n) > 0})
    for n in nums:
        for a in ia.get(str(n), []):
            if isinstance(a, dict) and a.get("login"):
                rec(str(a["login"]), str(a.get("role") or "reporter"), n, a.get("id"), str(a.get("name") or ""))
        if not offline_only:
            for ep, role in ((f"repos/{repo}/issues/{n}", "opener"), (f"repos/{repo}/issues/{n}/comments", "commenter")):
                try:
                    data = gh_json(["api", *(["--paginate"] if role == "commenter" else []), ep], runner=runner)
                except (RuntimeError, ValueError, OSError):
                    continue
                for row in ([data] if isinstance(data, dict) else (data if isinstance(data, list) else [])):
                    if isinstance(row, dict) and isinstance(row.get("user"), dict):
                        u = row["user"]
                        rec(str(u.get("login") or ""), role, n, u.get("id"), "", str(u.get("type") or ""))

    contributors = []
    for k in sorted(by_login):
        raw = by_login[k]
        o = ov.get(raw["login"]) or {}
        uid, name = o.get("id") or raw["id"], str(o.get("name") or raw["name"] or "").strip()
        if (not uid or not name) and not offline_only:
            try:
                p = gh_json(["api", f"users/{raw['login']}"], runner=runner)
                if isinstance(p, dict):
                    uid, name = uid or p.get("id"), name or str(p.get("name") or "").strip()
            except (RuntimeError, ValueError, OSError):
                pass
        ui = int(uid) if isinstance(uid, int) or (isinstance(uid, str) and uid.isdigit()) else None
        nm = name or raw["login"]
        em = noreply_email(raw["login"], ui or "")
        contributors.append({"login": raw["login"], "id": ui, "name": nm, "email": em, "issues": sorted(raw["issues"]), "roles": sorted(raw["roles"]), "trailer": f"Co-authored-by: {nm} <{em}>"})
    return {"repo": repo, "issues": nums, "contributors": contributors}


def render_coauthor_trailers(doc: dict[str, Any], *, exclude_logins: set[str] | None = None) -> list[str]:
    ex = {x.strip().casefold() for x in (exclude_logins or set()) if x.strip()}
    return [str(c["trailer"]) for c in doc.get("contributors", []) if c.get("login", "").casefold() not in ex]


def render_pr_acknowledgments(doc: dict[str, Any], *, exclude_logins: set[str] | None = None) -> str:
    ex = {x.strip().casefold() for x in (exclude_logins or set()) if x.strip()}
    rows = [f"- @{c['login']} ({c['name']}) — {', '.join(c.get('roles', []))} ({', '.join(f'#{n}' for n in c.get('issues', []))})" for c in doc.get("contributors", []) if c.get("login", "").casefold() not in ex]
    return "## Issue & Discussion Contributors\n\n" + ("\n".join(rows) if rows else "No external issue openers or commenters recorded.")


def pre_done_credits_problems(obs: dict[str, Any], root: Path | None = None) -> list[str]:
    raw = obs.get("linked_issues") or obs.get("closes_issues") or []
    issues = [int(x) for x in raw if str(x).isdigit()] if isinstance(raw, (list, tuple)) else []
    if not issues:
        return []
    doc = collect_issue_credits(str(obs.get("repo") or DEFAULT_REPO), issues, root=root, offline_only=bool(obs.get("offline_credits_only", True)))
    author = str(obs.get("author_login") or "").strip().casefold()
    combined = (str(obs.get("pr_body") or "") + "\n" + "\n".join(str(x) for x in (obs.get("commit_trailers") or []))).casefold()
    return [f"credits: missing Co-authored-by / PR mention for @{c['login']} (issues {c.get('issues')})" for c in doc.get("contributors", []) if c.get("login") and c["login"].casefold() != author and c["login"].casefold() not in combined and str(c.get("email") or "").casefold() not in combined]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--issues", nargs="+", type=int, required=True)
    p.add_argument("--repo", default=DEFAULT_REPO)
    p.add_argument("--exclude-login", action="append", default=[])
    p.add_argument("--offline", action="store_true")
    p.add_argument("--format", choices=("json", "trailers", "markdown"), default="json")
    a = p.parse_args(argv)
    doc = collect_issue_credits(a.repo, a.issues, offline_only=a.offline)
    ex = set(a.exclude_login)
    if a.format == "trailers":
        print("\n".join(render_coauthor_trailers(doc, exclude_logins=ex)))
    elif a.format == "markdown":
        print(render_pr_acknowledgments(doc, exclude_logins=ex))
    else:
        print(json.dumps({**doc, "trailers": render_coauthor_trailers(doc, exclude_logins=ex), "markdown": render_pr_acknowledgments(doc, exclude_logins=ex)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
