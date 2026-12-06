"""Issue #594: summary bugs, IDE redraw, narrow hosts, warm dependency cache."""

from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if _HARNESS.is_dir() and str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import importlib.util  # noqa: E402

from runtime.repo_layout import installer_entry  # noqa: E402


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise ImportError(path)
    spec.loader.exec_module(module)
    return module


BOOTSTRAP = _load("ce_bootstrap_594", installer_entry(ROOT, "bootstrap.py"))


def _visible_len(text: str) -> int:
    plain = ""
    index = 0
    while index < len(text):
        if text.startswith("\x1b[", index) or text.startswith("\x1b]", index):
            index += 2
            while index < len(text) and text[index] not in "\x07":
                if text[index].isalpha() and text[index - 1] != "]":
                    index += 1
                    break
                index += 1
            continue
        plain += text[index]
        index += 1
    return len(plain)


class _Tty(io.StringIO):
    def isatty(self) -> bool:
        return True


class InstallerUxPolishTest(unittest.TestCase):
    def test_zero_hosts_summary_has_no_name_error(self):
        with unittest.mock.patch.object(BOOTSTRAP, "detect_install_hosts", return_value=[]):
            report = BOOTSTRAP.format_install_report(
                project=Path("/project"),
                doctor_status="healthy",
                healthy=1,
                total=1,
                commit="a" * 40,
                clients={},
                repository="ShaftHQ/chaosengine-harness",
                source_label=None,
                elapsed="00:01",
            )
        self.assertIn("No supported AI agent", report)
        self.assertNotIn("Traceback", report)

    def test_degraded_attention_is_amber_and_names_the_fix(self):
        report = BOOTSTRAP.format_install_report(
            project=Path("/project"),
            doctor_status="healthy",
            healthy=19,
            total=20,
            commit="b" * 40,
            clients={"claude": {"status": "healthy"}},
            attention=(
                (
                    "mempalace-config",
                    "degraded",
                    "disagree",
                    "python3 .chaos-engine/install.py repair --project . --component mempalace",
                ),
            ),
            repository="ShaftHQ/chaosengine-harness",
            source_label=None,
            elapsed="00:02",
            unicode=True,
        )
        self.assertNotIn("Doctor healthy", report)
        self.assertIn("19/20", report)
        self.assertIn("Fix:", report)
        self.assertIn("repair --project . --component mempalace", report)

    def test_active_grok_is_in_next_and_trace_is_relative(self):
        detected = [("claude", "Claude Code", True), ("grok", "Grok", True)]
        with unittest.mock.patch.object(BOOTSTRAP, "detect_install_hosts", return_value=detected):
            report = BOOTSTRAP.format_install_report(
                project=Path("/project"),
                doctor_status="healthy",
                healthy=1,
                total=1,
                commit="c" * 40,
                clients={"claude": {"status": "healthy"}},
                repository="ShaftHQ/chaosengine-harness",
                source_label=None,
                elapsed="00:01",
                probes={"grok": {"status": "healthy"}},
                show_receipt_lines=False,
                width=100,
            )
        self.assertIn("grok", report[report.index("Next"):])
        self.assertIn(".chaos-engine-state/install-trace.json", report)
        self.assertNotIn("/project/.chaos-engine-state/install-trace.json", report)

    def test_jetbrains_redraw_is_append_only(self):
        stream = _Tty()
        environment = {"TERM": "xterm", "TERM_PROGRAM": "JetBrains-JediTerm", "COLUMNS": "60"}
        with unittest.mock.patch.dict(os.environ, environment, clear=True):
            reporter = BOOTSTRAP.InstallReporter(stream=stream, environ=environment)
            self.assertFalse(reporter.cursor)
            reporter.start("Resolve source", remaining=())
            reporter.close()
        self.assertNotIn("\x1b[?2026h", stream.getvalue())

    def test_live_frame_stays_inside_width_and_syncs(self):
        stream = _Tty()
        environment = {"TERM": "xterm", "COLUMNS": "60"}
        with unittest.mock.patch.dict(os.environ, environment, clear=True):
            reporter = BOOTSTRAP.InstallReporter(stream=stream, clock=lambda: 1.0, environ=environment)
            reporter.detail = "x" * 120
            reporter.start("Provision dependencies", remaining=("Verify installation",))
            reporter.close()
        output = stream.getvalue()
        self.assertIn("\x1b[?2026h", output)
        self.assertIn("\x1b[?2026l", output)
        for line in output.splitlines():
            self.assertLess(_visible_len(line), 60, line)

    def test_narrow_hosts_do_not_clip(self):
        detected = [
            ("claude", "Claude Code", True),
            ("codex", "Codex", True),
            ("grok", "Grok", True),
        ]
        with unittest.mock.patch.object(BOOTSTRAP, "detect_install_hosts", return_value=detected):
            report = BOOTSTRAP.format_install_report(
                project=Path("/project"),
                doctor_status="healthy",
                healthy=1,
                total=1,
                commit="d" * 40,
                clients={"claude": {}, "codex": {}, "grok": {}},
                repository="ShaftHQ/chaosengine-harness",
                source_label=None,
                elapsed="00:01",
                width=60,
                unicode=False,
            )
        for line in report.splitlines():
            self.assertLessEqual(len(line), 60, line)
        self.assertIn("claude (active)", report)
        self.assertIn("grok (active)", report)

    def test_warm_fingerprint_skips_uv_download(self):
        import runtime.dependencies as dependencies

        with tempfile.TemporaryDirectory() as tmp:
            generation = Path(tmp) / "generation"
            scripts = generation / "bootstrap" / "bin"
            scripts.mkdir(parents=True)
            (scripts / "uv").write_text("uv", encoding="utf-8")
            specification = {"tools": {"graphify": "1.0.0"}}
            fingerprint = dependencies.deps_fingerprint(specification)
            (generation / ".deps-fingerprint").write_text(fingerprint + "\n", encoding="utf-8")
            reporter = type("Reporter", (), {"detail": None})()

            def opener(*_args, **_kwargs):
                raise AssertionError("uv download ran")

            dependencies.provision_generation_runtimes(
                generation,
                Path(tmp) / "transaction",
                specification,
                opener=opener,
                reporter=reporter,
            )
        self.assertIn("cached", reporter.detail)

    def test_interrupt_restores_the_cursor(self):
        stream = io.StringIO()
        code = BOOTSTRAP.note_keyboard_interrupt("Download source", stream)
        self.assertEqual(130, code)
        text = stream.getvalue()
        self.assertIn("\x1b[?25h", text)
        self.assertIn("\x1b]9;4;0\x07", text)
        self.assertIn("Interrupted during Download source", text)


if __name__ == "__main__":
    unittest.main()
