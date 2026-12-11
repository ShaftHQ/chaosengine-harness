"""#787: Cross-session retro carry-over, pending-approval queue, BUG-01..11 & 8-state TUI."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
from runtime.repo_layout import hooks_root, runtime_root, tool_entry  # noqa: E402


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class Retro787Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = _load("ce_retro_parser_787", runtime_root(ROOT) / "retro_parser.py")
        cls.ledger = _load("ce_retro_ledger_787", runtime_root(ROOT) / "retro_ledger.py")
        cls.render = _load("ce_retro_render_787", runtime_root(ROOT) / "retro_render.py")
        cls.ce_ui = _load("ce_ui_787", runtime_root(ROOT) / "ce_ui.py")
        cls.guard = _load("ce_guard_787", hooks_root(ROOT) / "guard.py")
        cls.lifecycle = _load("ce_lifecycle_787", hooks_root(ROOT) / "lifecycle.py")

    def test_bug03_04_08_keep_inline_stop_start_and_backtick_sanitization(self):
        note = (
            "What happened: `guard_parts/02.py` dropped valid retrospectives.\n"
            "Why: governing parser premise omitted `Keep:` and inline `Stop:` headings.\n"
            "Keep: run `python3.14 harness/tool.py check` before every push.\n"
            "Stop: ignoring stderr when `gh pr merge` fails with exit=2; token=ghp_1234567890abcdef.\n"
            "Start: run `tool.py retro pending` at session close.\n"
            "Next action: Stop skipping tests in local runs.\n"
            "## Enhancements\n"
            "- awaiting approval: persist `Keep:`/`Stop:`/`Start:` into behavioral-memories.json\n"
        )
        self.assertTrue(self.guard._terminal_note_accepted(note))
        parsed = self.parser.parse_retrospective(note)
        self.assertTrue(parsed["valid_sections"])
        self.assertEqual("double-loop", parsed["loop_depth"])
        self.assertEqual(1, len(parsed["sections"]["keep_doing"]))
        self.assertEqual(1, len(parsed["sections"]["stop_doing"]))
        self.assertEqual(1, len(parsed["sections"]["start_doing"]))
        # Bullet starting with "Stop..." under Next action did not get misclassified as stop_doing
        self.assertEqual(["Stop skipping tests in local runs."], parsed["sections"]["next_action"])
        # BUG-08: backticks preserved, secret redacted
        stop_canon = next(r["canonical_text"] for r in parsed["rules"] if r["polarity"] == "STOP")
        self.assertIn("`gh pr merge`", stop_canon)
        self.assertNotIn("ghp_1234567890abcdef", stop_canon)
        self.assertIn("[redacted]", stop_canon)

    def test_carry_over_pending_queue_conflicts_quarantine_and_cli(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            proj = base / "proj"
            (proj / ".chaos-engine").mkdir(parents=True)
            (proj / ".chaos-engine" / "install.py").write_text("# install\n", encoding="utf-8")
            user_state = base / "user-state"
            env = {**os.environ, "CHAOS_ENGINE_STATE_DIR": str(user_state)}
            with mock.patch.dict(os.environ, env, clear=True):
                note = (
                    "What happened: hook retry loop.\n"
                    "Why: missing parser gate premise for `Keep:`.\n"
                    "Keep: always run `pytest -q` before pushing.\n"
                    "Stop: retrying failing hook commands without reading stderr.\n"
                    "Start: run `tool.py retro pending` before close.\n"
                    "Next action: open check.\n"
                    "## Enhancements\n"
                    "- awaiting approval: add `retro` pending approval queue\n"
                )
                res = self.ledger.ingest_retrospective(proj, note, session_id="s787", commit_sha="abc1234", failed_or_retried=True)
                self.assertEqual("OF", res["episode"]["surprise_quadrant"])
                self.assertEqual(3, len(res["memories"]))
                self.assertGreaterEqual(len(res["pending"]), 1)
                self.assertLessEqual(res["digest_bytes"], 320)

                # SessionStart injects <= 320 B retro digest within 4096 B cap
                ss = self.lifecycle.session_start_context("tok", "Follow SKILL.md", session_id="s787-next", project=proj)
                self.assertLessEqual(len(ss.encode("utf-8")), self.lifecycle.SESSION_START_MAX_BYTES)
                self.assertIn("[retro]", ss)

                # Conflict resolution: Stop: always run `pytest -q` before pushing supersedes Keep
                conflict_note = (
                    "What happened: follow-up.\nWhy: tactical.\n"
                    "Keep: keep local cache warm.\n"
                    "Stop: always run `pytest -q` before pushing.\n"
                    "Start: verify shards.\nNext action: done.\n"
                    "## Enhancements\n- nothing actionable\n"
                )
                c_res = self.ledger.ingest_retrospective(proj, conflict_note, session_id="s787b")
                self.assertEqual(1, len(c_res["superseded"]))
                sup_id = c_res["superseded"][0]["id"]
                all_mems = self.ledger.list_memories(proj, scope="workspace")
                sup_row = next(m for m in all_mems if m["id"] == sup_id)
                self.assertEqual("superseded", sup_row["status"])

                # Feedback auto-quarantine at 2 harmful > helpful
                stop_id = next(m["id"] for m in all_mems if m["polarity"] == "STOP" and m["status"] != "superseded")
                self.ledger.record_memory_feedback(proj, stop_id, outcome="harmful")
                q_row = self.ledger.record_memory_feedback(proj, stop_id, outcome="harmful")
                self.assertEqual("quarantined", q_row["status"])
                self.assertNotIn(stop_id, self.ledger.wake_up_digest(proj))

                # Approve / Reject / Defer pending queue + negative-result suppression
                pend = self.ledger.list_pending(proj)
                apr_id = pend[0]["id"]
                rejected_title = pend[0]["title"]
                self.ledger.update_pending_status(proj, apr_id, "reject", reason="duplicate")
                # Re-ingesting identical rejected title does not re-queue
                re_res = self.ledger.ingest_retrospective(proj, note, session_id="s787c")
                self.assertFalse(any(p["title"] == rejected_title for p in re_res["pending"]))

                # Promotion requires weight >= 4 or helpful >= 3; fails with ValueError before, succeeds after
                keep_id = next(m["id"] for m in all_mems if m["polarity"] == "KEEP" and m["status"] == "active")
                with self.assertRaises(ValueError):
                    self.ledger.promote_rule(proj, keep_id, to="check")
                for _ in range(3):
                    self.ledger.record_memory_feedback(proj, keep_id, outcome="helpful")
                promo = self.ledger.promote_rule(proj, keep_id, to="check")
                self.assertEqual(0, promo["l1_bytes_delta"])
                self.assertIn("def check_", promo["artifact"])
                kpis = self.ledger.compute_meta_kpis(proj)
                self.assertIn("executable_promotion_ratio", kpis)

                # CLI tool.py retro smoke
                out = subprocess.check_output(
                    [sys.executable, str(tool_entry(ROOT)), "retro", "memories", "--json"],
                    cwd=proj,
                    env=env,
                    text=True,
                )
                self.assertIn("memories", json.loads(out))

    def test_bug10_8_state_tui_and_bug11_no_auto_merge_hint(self):
        sample = {
            "episode": {"id": "EP-20261211-01", "surprise_quadrant": "OF", "loop_depth": "double-loop"},
            "memories": [{"id": "RET-001", "polarity": "STOP", "scope": "user-global", "status": "active", "weight": 3, "text": "Stop retrying without stderr."}],
            "pending": [{"id": "APR-001", "candidate_kind": "upstream-enhancement", "portability_class": "upstream-harness", "title": "Accept Keep: alias"}],
            "superseded": [],
            "active_experiments": 1,
            "digest_bytes": 180,
        }
        for cols in (100, 48):
            caps = self.ce_ui.Capabilities(tty=True, cursor=True, color="truecolor", unicode=True, hyperlinks=False, width=cols)
            for state in ("default", "empty", "error", "offline", "disabled", "partial", "permission-denied"):
                out = self.render.render_retro_card(sample, state=state, caps=caps, mode="tty")
                self.assertTrue(out.strip(), (cols, state))
                for ln in out.splitlines():
                    self.assertLessEqual(len(ln), cols - 1, f"overflow cols={cols} state={state}: {ln!r}")
            self.assertEqual("", self.render.render_retro_card(sample, state="loading", caps=caps, mode="log"))
        parsed_json = json.loads(self.render.render_retro_card(sample, mode="json"))
        self.assertEqual("default", parsed_json["state"])
        self.assertEqual("", self.render.render_retro_card(sample, mode="quiet"))
        self.assertIn("[retro:saved]", self.render.render_retro_card(sample, mode="log"))

        # BUG-11: _next_action_merge_reason never recommends `gh pr merge ... --auto`
        msg = "Next action: merge PR 999\n"
        reason = self.guard._next_action_merge_reason({"last_assistant_message": msg, "cwd": str(ROOT)})
        self.assertIn("999", reason)
        self.assertNotIn("--auto", reason)


if __name__ == "__main__":
    unittest.main()
