"""Offline epic verification suite for #635: Obsidian-compatible raw/ + wiki/ domain vault."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
from runtime.repo_layout import ensure_import_path, hooks_root, runtime_root, tool_entry  # noqa: E402

ensure_import_path(ROOT)
import runtime.brain_bridge as brain_bridge  # noqa: E402
import runtime.domain_vault as domain_vault  # noqa: E402
import runtime.explore as explore  # noqa: E402
import runtime.intake as intake  # noqa: E402
import runtime.plan_model as plan_model  # noqa: E402
import runtime.pre_done_review as pre_done_review  # noqa: E402
import runtime.user_overlay as user_overlay  # noqa: E402


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_vault_skeleton_external_path_and_non_destructive_lifecycle(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    proj = tmp_path / "proj"
    proj.mkdir()
    overlay = user_overlay.project_overlay(proj)
    created = user_overlay.ensure_skeleton(overlay)
    for expected in ("raw/", "raw/assets/", "wiki/", "wiki/domain/", "wiki/entities/", "wiki/concepts/", "wiki/decisions/", "wiki/index.md", "wiki/log.md"):
        assert expected in created
    (overlay / "wiki" / "index.md").write_text("# Custom Index\n", encoding="utf-8")
    assert "wiki/index.md" not in user_overlay.ensure_skeleton(overlay)
    assert (overlay / "wiki" / "index.md").read_text(encoding="utf-8") == "# Custom Index\n"

    # External Obsidian vault path (~ / abs) in .chaos-engine.toml
    ext_vault = tmp_path / "ext-obsidian-vault"
    monkeypatch.setenv("HOME", str(tmp_path))
    (proj / ".chaos-engine.toml").write_text('[overlay]\npath = "~/ext-obsidian-vault"\nvault_mode = true\n', encoding="utf-8")
    assert user_overlay.project_overlay(proj) == ext_vault.resolve()
    assert user_overlay.vault_mode(proj) is True
    user_overlay.ensure_skeleton(ext_vault)
    assert (ext_vault / "raw" / "assets").is_dir() and (ext_vault / "wiki" / "domain").is_dir()


def test_raw_immutability_guard_blocks_edits_and_allows_reads_and_new_ingest(tmp_path: Path) -> None:
    proj = tmp_path / "proj"
    proj.mkdir()
    overlay = user_overlay.project_overlay(proj)
    user_overlay.ensure_skeleton(overlay)
    raw_doc = overlay / "raw" / "prd.md"
    raw_doc.write_text("# Immutable PRD\n", encoding="utf-8")

    guard = _load(hooks_root(ROOT) / "guard.py", "ce_guard_635")
    for tool_name, tool_input, cmds in (
        ("Edit", {"file_path": str(raw_doc)}, ()),
        ("Write", {"file_path": str(raw_doc)}, ()),
        ("MultiEdit", {"file_path": ".chaos-engine-user/raw/prd.md"}, ()),
        ("Edit", {"patch": f"--- a/{raw_doc}\n+++ b/{raw_doc}\n"}, ()),
        ("Bash", {}, (f"rm -f {raw_doc}",)),
        ("Bash", {}, (f"echo hack > {raw_doc}",)),
    ):
        reason = guard.raw_vault_immutable_reason(tool_name, tool_input, cmds, root=proj)
        assert "raw/ sources are immutable" in reason

    # Reads and brand-new target writes are allowed; second overwrite is refused by ingest
    assert guard.raw_vault_immutable_reason("Read", {"file_path": str(raw_doc)}, (), root=proj) == ""
    new_clip = overlay / "raw" / "new-clip.md"
    assert guard.raw_vault_immutable_reason("Write", {"file_path": str(new_clip)}, (), root=proj) == ""
    res = domain_vault.ingest(proj, name="clip.md", content="# Clipped spec\n")
    assert Path(res["path"]).is_file()
    with pytest.raises(FileExistsError):
        domain_vault.ingest(proj, name="clip.md", content="# Overwrite attempt\n")


def test_vault_engine_lint_file_back_retrieval_and_sessionstart_indicator(tmp_path: Path) -> None:
    proj = tmp_path / "proj"
    proj.mkdir()
    overlay = user_overlay.project_overlay(proj)
    user_overlay.ensure_skeleton(overlay)
    (overlay / "raw" / "pricing.md").write_text("# Raw Pricing PRD\n", encoding="utf-8")

    # scan-raw detects unprocessed drop; file-back compiles domain note + updates log.md + index.md
    assert domain_vault.scan_raw(proj)["unprocessed"] == ["raw/pricing.md"]
    fb = domain_vault.file_back(
        proj,
        title="Checkout Pricing Rules",
        kind="domain",
        body="Minimum basket uses harness/runtime/user_overlay.py::project_overlay for vault lookup. Links [[pricing.md]] and [[pricing-glossary]].",
        sources=["raw/pricing.md"],
        tags=["pricing", "domain"],
        links=["pricing-glossary"],
    )
    assert Path(fb["path"]).is_file()
    assert domain_vault.scan_raw(proj)["unprocessed"] == []
    index_text = (overlay / "wiki" / "index.md").read_text(encoding="utf-8")
    assert "[[domain/checkout-pricing-rules]]" in index_text
    assert "file-back" in (overlay / "wiki" / "log.md").read_text(encoding="utf-8")

    # MemPalace kb_domain room mapping, auto-synced KG triples, retrieve_overlay, brain explain, SessionStart 1-liner
    assert explore.ROOMS["wiki/domain"] == "kb_domain" and explore.ROOMS["wiki/decisions"] == "kb_app"
    assert (proj / ".chaos-engine-state" / "overlay-index.json").is_file()
    kg_page = brain_bridge.kg_query(proj, "checkout-pricing-rules")
    assert kg_page["degraded"] is False and any(t["predicate"] == "anchors" for t in kg_page["triples"])
    synced = explore.reindex(proj)
    assert "kb_domain" in synced["rooms"] and synced["count"] >= 1
    hit = explore.retrieve_overlay(proj, "Checkout Pricing Rules")
    assert any("wiki/domain/checkout-pricing-rules.md" in h["path"] for h in hit["hits"])
    explained = brain_bridge.explain_with_context(proj, "harness/runtime/user_overlay.py::project_overlay")
    assert any("checkout-pricing-rules.md" in row["path"] for row in explained["vault_notes"])
    assert any(t["predicate"] == "anchors" for t in explained["decisions"]["triples"])
    entry = user_overlay.entry_lines(proj)
    assert "Domain vault: 1 wiki pages (0 unprocessed in raw/)" in entry

    # Lint catches all 6 fault classes
    fake_tok = "eyJ" + ("a" * 12) + ".eyJ" + ("b" * 12)
    (overlay / "wiki" / "concepts" / "pricing-glossary.md").write_text(
        "---\ntitle: Pricing Glossary\ntype: concept\ntags: [\"pricing\"]\nsources: [\"raw/pricing.md\"]\nupdated_at: 2020-01-01\nverified_by: tester\nstatus: active\n---\n\nSee [[checkout-pricing-rules]] and [[missing-note]]. Token: "
        + fake_tok
        + "\n",
        encoding="utf-8",
    )
    (overlay / "wiki" / "entities" / "bad.md").write_text("# No frontmatter and one word.\nMinimum basket uses project overlay vault lookup.\n", encoding="utf-8")
    (overlay / "wiki" / "entities" / "dup.md").write_text(
        "---\ntitle: Dup\ntype: entity\ntags: []\nsources: []\nupdated_at: 2026-12-08\nverified_by: x\nstatus: active\n---\nMinimum basket uses project overlay vault lookup for domain pricing rules and notes today.\n[[index]] [[pricing-glossary]]\n",
        encoding="utf-8",
    )
    (overlay / "wiki" / "entities" / "dup2.md").write_text(
        "---\ntitle: Dup2\ntype: entity\ntags: []\nsources: []\nupdated_at: 2026-12-08\nverified_by: x\nstatus: active\n---\nMinimum basket uses project overlay vault lookup for domain pricing rules and notes today.\n[[index]] [[pricing-glossary]]\n",
        encoding="utf-8",
    )
    codes = {f["code"] for f in domain_vault.lint(proj)}
    assert {"broken-wikilink", "orphan", "missing-frontmatter", "stale", "near-duplicate", "secret-leak"} <= codes

    # CLI wiring via tool.py vault status
    cli = subprocess.run([sys.executable, str(tool_entry(ROOT)), "vault", "status", "--project", str(proj)], cwd=str(ROOT), capture_output=True, text=True, check=False)
    assert cli.returncode == 0 and json.loads(cli.stdout)["wiki_pages"] >= 4


def test_issue_698_intake_business_kb_impact_lint_and_gate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    proj = tmp_path / "app"
    (proj / "src").mkdir(parents=True)
    (proj / "tests").mkdir(parents=True)
    (proj / ".chaos-engine").mkdir()
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    monkeypatch.setenv("CHAOS_ENGINE_STATE_ROOT", str(tmp_path / "ce-state"))
    monkeypatch.chdir(proj)

    (proj / "src" / "pricing.py").write_text(
        "@app.get('/api/pricing/quote')\n"
        "class OrderQuote:\n"
        "    pass\n"
        "def quote_total(total: int) -> int:\n"
        "    if total < 50:  # minimum basket threshold\n"
        "        raise ValueError('minimum basket')\n"
        "    return total\n",
        encoding="utf-8",
    )
    (proj / "tests" / "test_pricing.py").write_text("def test_quote_total():\n    assert True\n", encoding="utf-8")

    # 1. Ref parsing + needs-auth fail-safe without tokens
    assert intake.parse_work_item_ref("https://acme.atlassian.net/browse/PAY-42")["provider"] == "jira"
    assert intake.parse_work_item_ref("AB#99")["provider"] == "azure-boards"
    assert intake.parse_work_item_ref("ShaftHQ/chaosengine-harness#698")["provider"] == "github"
    assert intake.parse_work_item_ref("gl#17")["provider"] == "gitlab"
    for var in ("JIRA_API_TOKEN", "JIRA_BASE_URL", "AZURE_DEVOPS_EXT_PAT", "ADO_PAT", "GITLAB_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    blocked = intake.hydrate_work_item(proj, "PAY-42", transport=lambda p: intake._default_transport({"provider": "jira", "id": "PAY-42", "url": "PAY-42"}))
    assert blocked["status"] == "needs-auth"

    # 2. Jira ADF + Azure HTML + GitHub --seed-plan hydration with secret scrubbing
    fake_tok = "ghp_" + ("A" * 24)
    jira_res = intake.hydrate_work_item(
        proj,
        "https://acme.atlassian.net/browse/PAY-42",
        transport=lambda p: {
            "status": "ok",
            "source": "mock:jira",
            "payload": {
                "key": "PAY-42",
                "fields": {
                    "summary": "Checkout minimum basket quote",
                    "status": {"name": "Ready"},
                    "description": {
                        "type": "doc",
                        "content": [
                            {"type": "heading", "attrs": {"level": 2}, "content": [{"type": "text", "text": "Acceptance Criteria"}]},
                            {"type": "bulletList", "content": [{"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": f"Return quote under 200ms token {fake_tok}"}]}]}]},
                            {"type": "paragraph", "content": [{"type": "text", "text": "Should provide clean UX."}]},
                        ],
                    },
                },
            },
        },
        seed_plan=True,
        plan_task="pay-42",
    )
    assert jira_res["status"] == "ok" and jira_res["seeded_plan"] == "pay-42"
    assert fake_tok not in Path(jira_res["raw_path"]).read_text(encoding="utf-8")
    assert any("AC-1" == ac["id"] for ac in jira_res["acceptance_criteria"])
    assert any("ambiguous" in q.casefold() or "clean" in q.casefold() for q in jira_res["open_questions"])
    assert (proj / ".chaos-engine-state" / "plans" / "pay-42.json").is_file() or plan_model.load("pay-42") is not None

    ado_res = intake.hydrate_work_item(
        proj,
        "AB#77",
        transport=lambda p: {
            "status": "ok",
            "source": "mock:ado",
            "payload": {
                "id": 77,
                "fields": {
                    "System.Title": "Quote endpoint HTML spec",
                    "System.State": "Active",
                    "System.Description": "<p>Compute <strong>order</strong> quote &amp; validate.</p>",
                    "Microsoft.VSTS.Common.AcceptanceCriteria": "<ul><li>Reject total &lt; 50 with HTTP 400</li></ul>",
                },
            },
        },
    )
    assert ado_res["id"] == "AB#77" and any("Reject total < 50" in ac["text"] for ac in ado_res["acceptance_criteria"])

    # 3. build_kb + kb_impact + new lint codes
    kb = domain_vault.build_kb(proj)
    assert kb["counts"]["routes"] >= 1 and any("capabilities/" in p for p in kb["written"])
    assert any("rules/" in p for p in kb["written"])
    impact = domain_vault.kb_impact(proj, "/api/pricing/quote")
    assert impact["query"] == "/api/pricing/quote" and impact["touched_capabilities"] and impact["code_entrypoints"]

    overlay = user_overlay.project_overlay(proj)
    (overlay / "wiki" / "rules" / "bad-rule.md").write_text(
        "---\ntitle: Bad Rule\ntype: rule\ntags: []\nsources: []\nupdated_at: 2026-12-08\nverified_by: x\nstatus: active\n---\nMissing file `src/missing.py:99`.\n[[index]] [[traceability-matrix]]\n",
        encoding="utf-8",
    )
    (overlay / "wiki" / "rules" / "orphan-rule.md").write_text(
        "---\ntitle: Orphan Rule\ntype: rule\ntags: []\nsources: []\nupdated_at: 2026-12-08\nverified_by: x\nstatus: active\n---\nUnanchored invariant prose without citation.\n[[index]] [[traceability-matrix]]\n",
        encoding="utf-8",
    )
    codes = {f["code"] for f in domain_vault.lint(proj)}
    assert {"broken-code-citation", "orphan-rule"} <= codes

    # 4. Pre-done mechanical gate + CLI wiring
    problems = pre_done_review.mechanical_problems(
        {"project_root": str(proj), "product_domain_changed": True, "kb_synced": False, "kb_lint_clean": False}
    )
    assert any("business-kb:" in p for p in problems) and any("vault lint" in p for p in problems)
    cli_kb = subprocess.run([sys.executable, str(tool_entry(ROOT)), "kb", "impact", "/api/pricing/quote", "--project", str(proj)], cwd=str(ROOT), capture_output=True, text=True, check=False)
    assert cli_kb.returncode == 0 and "src/pricing.py" in cli_kb.stdout
