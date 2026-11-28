"""Issue 333: on-demand SHAFT CLI, MCP, and skills route is instruction text plus contract tests."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "references/shaft-on-demand.md"
SKILL = ROOT / "skills/chaos-engine/SKILL.md"
ROUTING = ROOT / "packs/shaft/routing.md"
ROUTE_START = "<!-- HARNESS-ROUTES:START -->"
ROUTE_END = "<!-- HARNESS-ROUTES:END -->"


class ShaftOnDemand333Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = REFERENCE.read_text(encoding="utf-8")
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.routing = ROUTING.read_text(encoding="utf-8")

    def route_block(self) -> str:
        match = re.search(
            re.escape(ROUTE_START) + r"(.*?)" + re.escape(ROUTE_END),
            self.skill,
            re.S,
        )
        self.assertIsNotNone(match)
        return match.group(1)

    def test_installer_contract_paths_and_flags(self):
        for item in (
            "41ce1ff76d5cbdf951d217c1076f2b56e9762a98",
            "Linux and macOS: `scripts/mcp/install-shaft-agentic-tools.sh`",
            "Windows: `scripts/mcp/install-shaft-agentic-tools.ps1`",
            "`--install-shaft-cli`",
            "`--install-shaft-skills`",
            "`--version` (default `LATEST`)",
            "`--client`",
            "MCP is the default install and needs no extra flag",
            "`grok` is an installer target",
            "Do not invent a different flag",
            "Do not run the SHAFT installer",
        ):
            with self.subTest(item=item):
                self.assertIn(item, self.reference)

    def test_catalog_boundary_keeps_shaft_mcp_out(self):
        for item in (
            "The default catalog, the owned server list, and the published `.mcp.json` do not gain `shaft-mcp` or `shaft_mcp`",
            "A consumer-installed `shaft-mcp` entry stays",
            "do not add a doctor row that deletes it",
        ):
            with self.subTest(item=item):
                self.assertIn(item, self.reference)

    def test_web_and_desktop_web_select_one_launcher_then_two_skills(self):
        self.assertIn(
            "- Web and desktop-web: select the launcher with `--install-shaft-cli` "
            "and `--install-shaft-skills`, then load `shaft-developer` and `shaft-web-actions`.",
            self.reference,
        )

    def test_api_selects_same_launcher_then_api_specialist(self):
        self.assertIn(
            "- API: select the same launcher with `--install-shaft-cli` "
            "and `--install-shaft-skills`, then load `shaft-api-testing`.",
            self.reference,
        )

    def test_mobile_escalates_only_on_reported_toolchain_gap(self):
        self.assertIn(
            "- Mobile: select the same launcher with `--install-shaft-cli` "
            "and `--install-shaft-skills`, then load `shaft-mobile-actions`. "
            "Load `shaft-mobile-env` only after the mobile specialist reports a "
            "missing JDK, Appium, SDK, or emulator.",
            self.reference,
        )

    def test_scope_exclusions(self):
        self.assertIn(
            "A mobile web page opened in a desktop browser is web, not mobile.",
            self.reference,
        )
        self.assertIn(
            "A docs ask and a native desktop ask (desktop app, window, Notepad) "
            "do not select the launcher and do not load `shaft-web-actions`.",
            self.reference,
        )
        self.assertIn("install nothing", self.reference)

    def test_healthy_pair_omits_flags(self):
        self.assertIn(
            "If `shaft` is already on PATH, omit `--install-shaft-cli`.",
            self.reference,
        )
        self.assertIn(
            "If `shaft-developer` is already loadable, omit `--install-shaft-skills`.",
            self.reference,
        )
        self.assertIn("Do not reinstall a healthy pair.", self.reference)

    def test_receipt_tag_and_non_interactive_contract(self):
        self.assertIn(
            "An add-on receipt tag is the `--version` value; otherwise it is `LATEST`.",
            self.reference,
        )
        self.assertIn(
            "CI, no TTY, and offline print the launcher command and do not install.",
            self.reference,
        )
        self.assertIn(
            "A failed install prints the command and must not mark `shaft-mcp` as a "
            "ChaosEngine-owned server.",
            self.reference,
        )

    def test_one_specialist_cli_over_mcp_and_quiet_report(self):
        self.assertIn("Load one specialist at a time.", self.reference)
        self.assertIn("Do not start BrowserStack.", self.reference)
        self.assertIn("Prefer CLI over MCP when both exist.", self.reference)
        self.assertIn("one short status line", self.reference.lower())
        self.assertIn(
            "Do not write cookies, storage-state files, or keyring material.",
            self.reference,
        )

    def test_skill_route_row_is_inside_the_markers(self):
        block = self.route_block()
        rows = [line for line in block.splitlines() if "shaft-on-demand" in line]
        self.assertEqual(1, len(rows))
        self.assertIn("| SHAFT on demand |", rows[0])
        self.assertIn(
            "a web, desktop-web, API, or mobile automation ask needs a missing "
            "SHAFT CLI, MCP, or skills",
            rows[0],
        )
        self.assertIn(
            "[shaft-on-demand.md](../../references/shaft-on-demand.md)",
            rows[0],
        )

    def test_pack_routing_keeps_flag_and_adds_one_pointer(self):
        rows = [
            line for line in self.routing.splitlines()
            if line.startswith("| User project, add-on missing |")
        ]
        self.assertEqual(1, len(rows))
        self.assertIn("--with-shaft-engine-users", rows[0])
        self.assertIn("references/shaft-on-demand.md", rows[0])
        self.assertIn("Do not invent SHAFT client syntax.", rows[0])


if __name__ == "__main__":
    unittest.main()
