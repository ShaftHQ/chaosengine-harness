#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, time, urllib.error, urllib.request
from pathlib import Path
from typing import Any, Mapping, Sequence

GOOGLE_AGENT_USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
GITHUB_HARD_BODY_LIMIT = 65536
_SECRET_RE = re.compile(r"(gh[pousr]_[A-Za-z0-9_]{16,}|github_pat_[A-Za-z0-9_]{16,})")
_EVIDENCE_RE = re.compile(r"(^##\s+Evidence\s+Pack\b[\s\S]*?)(?=^##\s+|\Z)", re.IGNORECASE | re.MULTILINE)


class GitHubBatchError(RuntimeError): pass
class GitHubConfigError(GitHubBatchError): pass
class BodyLengthValidationError(GitHubBatchError): pass
class ActivePullRequestLockError(GitHubBatchError): pass


class GitHubAPIError(GitHubBatchError):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(f"GitHub API error ({status}): {message}")
        self.status = status


def redact_secrets(text: str, raw_token: str | None = None) -> str:
    c = _SECRET_RE.sub("[REDACTED_GITHUB_TOKEN]", text or "")
    return c.replace(raw_token.strip(), "[REDACTED_GITHUB_TOKEN]") if (raw_token and raw_token.strip()) else c


def load_github_token(token_file: Path | None = None, environ: Mapping[str, str] | None = None, search_paths: Sequence[Path] | None = None) -> str:
    env = os.environ if environ is None else environ
    for k in ("GITHUB_TOKEN", "GH_TOKEN"):
        if str(env.get(k) or "").strip():
            return str(env[k]).strip()
    for p in ([Path(token_file)] if token_file else []) + list(search_paths or []):
        if p.is_file():
            for ln in p.read_text(encoding="utf-8").splitlines():
                st = ln.strip()
                if st and not st.startswith("#"):
                    st = st.split("=", 1)[1].strip().strip('"\'') if "=" in st else st
                    if st:
                        return st
    if shutil.which("gh"):
        r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=5, check=False)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    raise GitHubConfigError("No GitHub token found.")


def validate_body_length(body: str, max_chars: int = GITHUB_HARD_BODY_LIMIT) -> int:
    if len(body or "") > max_chars:
        raise BodyLengthValidationError(f"Body {len(body)} > {max_chars} chars.")
    return len(body or "")


def extract_evidence_pack(existing_body: str) -> str | None:
    m = _EVIDENCE_RE.search(existing_body or "")
    return m.group(1).strip() if m else None


def parse_repo(slug: str) -> tuple[str, str]:
    pts = [p.strip() for p in (slug or "").strip("/").split("/") if p.strip()]
    if len(pts) != 2 or any(p in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", p) for p in pts):
        raise GitHubConfigError(f"Expected 'owner/repo', got {slug!r}")
    return pts[0], pts[1]


class GitHubBatchClient:
    def __init__(self, token: str | None = None, *, api_base: str = "https://api.github.com", max_retries: int = 3) -> None:
        self._token, self.api_base, self.max_retries = token, api_base.rstrip("/"), max_retries

    def _req(self, method: str, path: str, payload: dict[str, Any] | None = None) -> Any:
        import urllib.parse

        url = path if path.startswith(("http://", "https://")) else f"{self.api_base}/{path.lstrip('/')}"
        parsed_url, parsed_base = urllib.parse.urlsplit(url), urllib.parse.urlsplit(self.api_base)
        if parsed_url.scheme not in {"http", "https"} or (parsed_url.scheme == "http" and parsed_url.hostname not in {"127.0.0.1", "localhost"}):
            raise GitHubConfigError(f"Refused insecure or invalid API URL: {url}")
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        hdrs = {"User-Agent": GOOGLE_AGENT_USER_AGENT, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
        if self._token and parsed_url.scheme == parsed_base.scheme and parsed_url.netloc == parsed_base.netloc:
            hdrs["Authorization"] = f"Bearer {self._token}"
        if data is not None:
            hdrs["Content-Type"] = "application/json; charset=utf-8"
        for i in range(self.max_retries):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=hdrs, method=method.upper()), timeout=30) as r:
                    raw = r.read().decode("utf-8")
                    return json.loads(raw) if raw.strip() else {}
            except urllib.error.HTTPError as e:
                msg = e.read().decode("utf-8", errors="replace")
                if e.code in {429, 502, 503, 504} and i + 1 < self.max_retries:
                    time.sleep(1.5 * (i + 1))
                    continue
                raise GitHubAPIError(e.code, redact_secrets(msg[:400], self._token)) from e
        raise GitHubAPIError(503, "Exhausted retries")

    def graphql(self, q: str, v: dict[str, Any] | None = None) -> dict[str, Any]:
        r = self._req("POST", "/graphql", {"query": q, "variables": v or {}})
        if isinstance(r, dict) and r.get("errors"):
            raise GitHubAPIError(422, redact_secrets(json.dumps(r["errors"]), self._token))
        return r.get("data", {}) if isinstance(r, dict) else {}

    def get_issue(self, repo: str, num: int) -> dict[str, Any]:
        o, n = parse_repo(repo)
        return self._req("GET", f"/repos/{o}/{n}/issues/{num}")

    def check_active_pr_lock(self, doc: Mapping[str, Any], *, allow_pr: bool = False) -> None:
        if "pull_request" in doc and not allow_pr:
            raise ActivePullRequestLockError(f"#{doc.get('number')} is a PR.")

    def create_epic(self, repo: str, title: str, body: str, labels: Sequence[str] = ()) -> dict[str, Any]:
        validate_body_length(body)
        o, n = parse_repo(repo)
        return self._req("POST", f"/repos/{o}/{n}/issues", {"title": title, "body": body, **({"labels": list(labels)} if labels else {})})

    def edit_body_in_place(self, repo: str, num: int, body: str, *, title: str | None = None, preserve_evidence: bool = True) -> dict[str, Any]:
        o, n = parse_repo(repo)
        cur = self.get_issue(repo, num)
        self.check_active_pr_lock(cur)
        ev = extract_evidence_pack(str(cur.get("body") or "")) if (preserve_evidence and "## Evidence Pack" not in body) else None
        final = (body.rstrip() + "\n\n" + ev + "\n") if ev else body
        validate_body_length(final)
        return self._req("PATCH", f"/repos/{o}/{n}/issues/{num}", {"body": final, **({"title": title} if title else {})})

    def set_labels(self, repo: str, num: int, labels: Sequence[str]) -> Any:
        o, n = parse_repo(repo)
        return self._req("PUT", f"/repos/{o}/{n}/issues/{num}/labels", {"labels": list(labels)})

    def set_issue_type_graphql(self, node_id: str, type_id: str) -> dict[str, Any]:
        return self.graphql("mutation($id:ID!,$tid:ID!){updateIssue(input:{id:$id,issueTypeId:$tid}){issue{id number}}}", {"id": node_id, "tid": type_id})

    def close_consolidated(self, repo: str, num: int, ref: str) -> dict[str, Any]:
        o, n = parse_repo(repo)
        self.check_active_pr_lock(self.get_issue(repo, num))
        self._req("POST", f"/repos/{o}/{n}/issues/{num}/comments", {"body": f"Consolidated into {ref}."})
        return self._req("PATCH", f"/repos/{o}/{n}/issues/{num}", {"state": "closed", "state_reason": "not_planned"})

    def execute_batch(self, manifest: Mapping[str, Any]) -> list[dict[str, Any]]:
        al, out = {}, []
        for op in manifest.get("operations", []):
            k, rp = str(op["op"]), str(op["repo"])
            b = Path(str(op["body_file"])).read_text(encoding="utf-8") if op.get("body_file") else str(op.get("body") or "")
            for ak, av in al.items():
                b = b.replace(f"{{{{{ak}}}}}", av)
            if k == "create":
                c = self.create_epic(rp, str(op["title"]), b, op.get("labels") or ())
                if op.get("alias"):
                    al[str(op["alias"])] = f"{rp}#{c['number']}"
                out.append({"op": k, "repo": rp, "number": c["number"]})
            elif k == "edit_in_place":
                e = self.edit_body_in_place(rp, int(op["number"]), b, title=op.get("title"))
                out.append({"op": k, "repo": rp, "number": e["number"]})
            elif k == "labels":
                self.set_labels(rp, int(op["number"]), op.get("labels") or ())
                out.append({"op": k, "repo": rp, "number": int(op["number"])})
            elif k == "close_consolidated":
                rf = str(op["epic_ref"])
                for ak, av in al.items():
                    rf = rf.replace(f"{{{{{ak}}}}}", av)
                self.close_consolidated(rp, int(op["number"]), rf)
                out.append({"op": k, "repo": rp, "number": int(op["number"])})
            else:
                raise GitHubConfigError(f"Unknown op: {k}")
        return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--token-file", type=Path)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nm, has_n in (("create", False), ("edit", True)):
        p = sub.add_parser(nm)
        p.add_argument("--repo", required=True)
        p.add_argument("--title", required=not has_n)
        p.add_argument("--body-file", type=Path, required=True)
        (p.add_argument("--number", type=int, required=True) if has_n else p.add_argument("--label", action="append", default=[]))
    sub.add_parser("batch").add_argument("manifest", type=Path)
    ns = ap.parse_args(argv)
    c = GitHubBatchClient(load_github_token(ns.token_file))
    res = (
        c.create_epic(ns.repo, ns.title, ns.body_file.read_text(encoding="utf-8"), ns.label) if ns.cmd == "create"
        else c.edit_body_in_place(ns.repo, ns.number, ns.body_file.read_text(encoding="utf-8"), title=ns.title) if ns.cmd == "edit"
        else c.execute_batch(json.loads(ns.manifest.read_text(encoding="utf-8")))
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
