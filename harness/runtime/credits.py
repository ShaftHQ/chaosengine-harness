#!/usr/bin/env python3
"""Issue opener, commenter, and PR co-author attribution (#709)."""
from __future__ import annotations

import argparse
import json
import subprocess  # nosec B404
import time
from pathlib import Path
from typing import Any

DEFAULT_REPO = "ShaftHQ/chaosengine-harness"
KNOWN_BOT_LOGINS = frozenset({
    "github-actions",
    "dependabot",
    "renovate",
    "copilot-swe-agent",
    "codecov",
    "coderabbitai",
    "cursoragent",
    "claude",
    "anthropic",
    "actions-user",
})
_DUPLICATE_SUFFIX_RE = ("-qa", "-dev", "-work", "-alt", "-test", "-bot")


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
        if isinstance(doc, dict):
            doc.setdefault("accountMerges", {})
            doc.setdefault("issueAliases", {})
            doc.setdefault("userOverrides", {})
            return doc
        return {"accountMerges": {}, "issueAliases": {}, "userOverrides": {}}
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {"accountMerges": {}, "issueAliases": {}, "userOverrides": {}}


def resolve_account_merge(login: str, aliases: dict[str, Any]) -> str:
    """Resolve secondary/duplicate GitHub logins through ``accountMerges`` (case-insensitive)."""
    merges_raw = aliases.get("accountMerges") or {}
    if not isinstance(merges_raw, dict):
        return login.strip()
    folded: dict[str, str] = {}
    for key, value in merges_raw.items():
        if isinstance(value, dict):
            target = str(value.get("canonicalLogin") or "").strip()
        else:
            target = str(value or "").strip()
        if str(key).strip() and target:
            folded[str(key).strip().casefold()] = target
    current = login.strip()
    seen: set[str] = set()
    while current and current.casefold() not in seen:
        seen.add(current.casefold())
        nxt = folded.get(current.casefold())
        if not nxt or nxt.casefold() == current.casefold():
            if nxt:
                current = nxt
            break
        current = nxt
    return current


def override_for_login(login: str, overrides: dict[str, Any]) -> dict[str, Any]:
    """Case-insensitive lookup inside ``userOverrides``."""
    if not isinstance(overrides, dict):
        return {}
    if login in overrides and isinstance(overrides[login], dict):
        return overrides[login]
    target = login.casefold()
    for k, v in overrides.items():
        if str(k).strip().casefold() == target and isinstance(v, dict):
            return v
    return {}


def detect_duplicate_accounts(records: list[dict[str, Any]]) -> list[tuple[str, str, str]]:
    """Heuristic detection of unmerged duplicate contributor accounts (-QA/-dev/stem/name)."""
    by_folded: dict[str, dict[str, Any]] = {}
    for row in records:
        login = str(row.get("login") or "").strip()
        if login and not is_bot_account(login):
            by_folded.setdefault(login.casefold(), row)
    suspects: list[tuple[str, str, str]] = []
    seen_pairs: set[tuple[str, str]] = set()
    def _stem(s: str) -> str:
        cur = s
        for suffix in _DUPLICATE_SUFFIX_RE:
            if cur.endswith(suffix):
                cur = cur[: -len(suffix)]
                break
        return cur.rstrip("0123456789-_")

    items = sorted(by_folded.items())
    for folded, row in items:
        login = str(row.get("login") or "").strip()
        stem_digits = _stem(folded)
        for other_folded, other_row in items:
            if other_folded == folded:
                continue
            other_login = str(other_row.get("login") or "").strip()
            other_stem = _stem(other_folded)
            reason = ""
            if stem_digits and stem_digits == other_stem:
                reason = "handle-stem-match"
            else:
                n1 = str(row.get("name") or "").strip().casefold()
                n2 = str(other_row.get("name") or "").strip().casefold()
                if n1 and n1 == n2 and n1 not in {folded, other_folded}:
                    reason = "display-name-match"
            if reason:
                pair = tuple(sorted((login, other_login), key=str.casefold))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    suspects.append((pair[0], pair[1], reason))
    return suspects


def _decode_json_stream(text: str) -> Any:
    """Decode single JSON value or concatenated `--paginate` JSON arrays (`[...][...]`)."""
    raw = (text or "").strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        dec = json.JSONDecoder()
        idx, items, n = 0, [], len(raw)
        while idx < n:
            while idx < n and raw[idx].isspace():
                idx += 1
            if idx >= n:
                break
            chunk, idx = dec.raw_decode(raw, idx)
            if isinstance(chunk, list):
                items.extend(chunk)
            elif chunk is not None:
                items.append(chunk)
        return items


def gh_json(args: list[str], *, runner=None, timeout: float = 10.0) -> Any:
    run_fn = runner or subprocess.run
    try:
        res = run_fn(["gh", *args], capture_output=True, text=True, check=False, timeout=timeout)  # nosec B603
    except TypeError:
        res = run_fn(["gh", *args], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {(res.stderr or res.stdout).strip()}")
    return _decode_json_stream(res.stdout or "null")


def _iter_rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict):
        return [payload]
    if not isinstance(payload, list):
        return []
    out: list[dict[str, Any]] = []
    for item in payload:
        if isinstance(item, list):
            out.extend(sub for sub in item if isinstance(sub, dict))
        elif isinstance(item, dict):
            out.append(item)
    return out


def collect_issue_credits(
    repo: str,
    issue_numbers: list[int],
    *,
    root: Path | None = None,
    runner=None,
    offline_only: bool = False,
    timeout_seconds: float = 15.0,
) -> dict[str, Any]:
    aliases = load_contributor_aliases(repo_root_from(root))
    ia, ov = aliases.get("issueAliases") or {}, aliases.get("userOverrides") or {}
    by_login: dict[str, dict[str, Any]] = {}
    deadline = time.monotonic() + max(0.5, float(timeout_seconds))

    def rec(login: str, role: str, issue: int, uid: Any = None, name: str = "", ut: str = "") -> None:
        raw_cl = login.strip()
        if not raw_cl or is_bot_account(raw_cl, ut):
            return
        cl = resolve_account_merge(raw_cl, aliases)
        if not cl or is_bot_account(cl, ut):
            return
        merged_from_other = cl.casefold() != raw_cl.casefold()
        e = by_login.setdefault(cl.casefold(), {"login": cl, "id": uid if not merged_from_other else None, "name": name if not merged_from_other else "", "issues": set(), "roles": set()})
        if not merged_from_other:
            e["id"], e["name"] = e["id"] or uid, e["name"] or name
        e["issues"].add(issue)
        e["roles"].add(role)

    nums = sorted({int(n) for n in issue_numbers if int(n) > 0})
    target_set = set(nums)
    for n in nums:
        for a in ia.get(str(n), []):
            if isinstance(a, dict) and a.get("login"):
                rec(str(a["login"]), str(a.get("role") or "reporter"), n, a.get("id"), str(a.get("name") or ""))

    if not offline_only and nums and time.monotonic() < deadline:
        gql_ok = False
        if runner is None and "/" in repo:
            owner, name = repo.split("/", 1)
            try:
                for i in range(0, len(nums), 25):
                    if time.monotonic() >= deadline:
                        break
                    chunk = nums[i:i + 25]
                    fields = " ".join(
                        f'i{n}: issue(number: {n}) {{ number author {{ login __typename ... on User {{ databaseId name }} }} comments(first: 100) {{ nodes {{ author {{ login __typename ... on User {{ databaseId name }} }} }} }} }}'
                        for n in chunk
                    )
                    query = f"query {{ repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {fields} }} }}"
                    gdata = gh_json(["api", "graphql", "-f", f"query={query}"], timeout=min(10.0, max(1.0, deadline - time.monotonic())))
                    gql_ok = True
                    rep_node = ((gdata or {}).get("data") or {}).get("repository") or {}
                    for n in chunk:
                        iss = rep_node.get(f"i{n}")
                        if not isinstance(iss, dict):
                            continue
                        au = iss.get("author")
                        if isinstance(au, dict):
                            ut = "Bot" if str(au.get("__typename") or "") == "Bot" else "User"
                            rec(str(au.get("login") or ""), "opener", n, au.get("databaseId"), str(au.get("name") or ""), ut)
                        for cm in ((iss.get("comments") or {}).get("nodes") or []):
                            cu = cm.get("author") if isinstance(cm, dict) else None
                            if isinstance(cu, dict):
                                ut = "Bot" if str(cu.get("__typename") or "") == "Bot" else "User"
                                rec(str(cu.get("login") or ""), "commenter", n, cu.get("databaseId"), str(cu.get("name") or ""), ut)
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
                gql_ok = False

        if not gql_ok and time.monotonic() < deadline:
            valid_issues: set[int] = set()
            try:
                issues_raw = gh_json(["api", "--paginate", f"repos/{repo}/issues?state=all&per_page=100"], runner=runner, timeout=min(10.0, max(1.0, deadline - time.monotonic())))
                for row in _iter_rows(issues_raw):
                    num = row.get("number")
                    if not isinstance(num, int) or num not in target_set or "pull_request" in row:
                        continue
                    valid_issues.add(num)
                    u = row.get("user")
                    if isinstance(u, dict):
                        rec(str(u.get("login") or ""), "opener", num, u.get("id"), "", str(u.get("type") or ""))
            except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
                valid_issues = set()
            if valid_issues and time.monotonic() < deadline:
                try:
                    comments_raw = gh_json(["api", "--paginate", f"repos/{repo}/issues/comments?per_page=100"], runner=runner, timeout=min(10.0, max(1.0, deadline - time.monotonic())))
                    for row in _iter_rows(comments_raw):
                        issue_url = str(row.get("issue_url") or "")
                        tail = issue_url.rsplit("/", 1)[-1]
                        if not tail.isdigit():
                            continue
                        num = int(tail)
                        if num not in valid_issues:
                            continue
                        u = row.get("user")
                        if isinstance(u, dict):
                            rec(str(u.get("login") or ""), "commenter", num, u.get("id"), "", str(u.get("type") or ""))
                except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
                    pass

    user_cache: dict[str, dict[str, Any]] = {}
    contributors = []
    for k in sorted(by_login):
        raw = by_login[k]
        o = override_for_login(raw["login"], ov)
        uid, name = o.get("id") or raw["id"], str(o.get("name") or raw["name"] or "").strip()
        if (not uid or not name) and not offline_only and time.monotonic() < deadline:
            ck = raw["login"].casefold()
            if ck not in user_cache:
                try:
                    p = gh_json(["api", f"users/{raw['login']}"], runner=runner, timeout=min(5.0, max(0.5, deadline - time.monotonic())))
                    user_cache[ck] = p if isinstance(p, dict) else {}
                except (RuntimeError, ValueError, OSError, subprocess.SubprocessError):
                    user_cache[ck] = {}
            cached = user_cache[ck]
            uid, name = uid or cached.get("id"), name or str(cached.get("name") or "").strip()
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
