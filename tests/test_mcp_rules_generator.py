from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import tomllib
import tomli_w
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "mcp_rules_generator.py"


def write_knowledge(root: Path) -> None:
    payload = {
        "schema_version": 3,
        "source_type": "tableau",
        "sources": [
            {
                "id": "tableau-workbook:sales",
                "type": "tableau_workbook",
                "name": "Sales & Forecast",
                "file": "sales.twb",
            }
        ],
        "entities": [
            {
                "id": "dashboard:sales:executive",
                "type": "dashboard",
                "name": "Executive Overview",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {},
            },
            {
                "id": "dashboard:sales:regional",
                "type": "dashboard",
                "name": "Regional Overview",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {},
            },
            {
                "id": "visual:sales:shared-kpi",
                "type": "visual",
                "name": "Shared KPI",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {},
            },
            {
                "id": "visual:sales:regional-map",
                "type": "visual",
                "name": "Regional Map",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {},
            },
            {
                "id": "metric:sales:revenue",
                "type": "metric",
                "name": "Revenue",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "semantic_status": "inferred",
                    "calculation_scope": "aggregate",
                    "usage": {
                        "status": "direct",
                        "direct_visual_ids": ["visual:sales:shared-kpi"],
                        "related_visual_ids": ["visual:sales:shared-kpi"],
                    },
                },
            },
            {
                "id": "calculation:sales:eligible-revenue",
                "type": "calculation",
                "name": "Eligible Revenue",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "formula_display": "SUM([Revenue])",
                    "classification": "Aggregate calculation",
                    "usage": {
                        "status": "dependency",
                        "direct_visual_ids": [],
                        "related_visual_ids": ["visual:sales:shared-kpi"],
                    },
                },
            },
            {
                "id": "calculation:sales:displayed-margin",
                "type": "calculation",
                "name": "Displayed Margin",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "formula_display": "[Revenue] / 100",
                    "formula_tableau": "[Revenue] / 100",
                    "classification": "Row-level calculation",
                    "usage": {
                        "status": "direct",
                        "direct_visual_ids": ["visual:sales:shared-kpi"],
                        "related_visual_ids": ["visual:sales:shared-kpi"],
                    },
                },
            },
            {
                "id": "field:sales:region",
                "type": "field",
                "name": "Região \"Norte\"",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "role": "dimension",
                    "datatype": "string",
                    "field_type": "Base field",
                    "usage": {
                        "status": "direct",
                        "direct_visual_ids": ["visual:sales:regional-map"],
                        "related_visual_ids": ["visual:sales:regional-map"],
                    },
                },
            },
            {
                "id": "field:sales:show-region",
                "type": "field",
                "name": "Show Region Helper",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "role": "dimension",
                    "datatype": "boolean",
                    "field_type": "Calculated",
                    "usage": {
                        "status": "direct",
                        "direct_visual_ids": ["visual:sales:regional-map"],
                        "related_visual_ids": ["visual:sales:regional-map"],
                    },
                },
            },
            {
                "id": "datasource:sales:orders",
                "type": "datasource",
                "name": "Orders",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {"internal_name": "orders"},
            },
            {
                "id": "metric:sales:unused-forecast",
                "type": "metric",
                "name": "Unused Forecast",
                "provenance": {"source_id": "tableau-workbook:sales"},
                "attributes": {
                    "semantic_status": "inferred",
                    "calculation_scope": "base_measure",
                    "usage": {
                        "status": "unused",
                        "direct_visual_ids": [],
                        "related_visual_ids": [],
                    },
                },
            },
        ],
        "relations": [
            {"from": "dashboard:sales:executive", "type": "contains", "to": "visual:sales:shared-kpi"},
            {"from": "dashboard:sales:regional", "type": "contains", "to": "visual:sales:shared-kpi"},
            {"from": "dashboard:sales:regional", "type": "contains", "to": "visual:sales:regional-map"},
            {"from": "visual:sales:shared-kpi", "type": "displays", "to": "metric:sales:revenue"},
            {"from": "visual:sales:shared-kpi", "type": "uses", "to": "calculation:sales:displayed-margin"},
            {"from": "metric:sales:revenue", "type": "calculated_by", "to": "calculation:sales:eligible-revenue"},
            {"from": "visual:sales:regional-map", "type": "uses", "to": "field:sales:region"},
            {"from": "visual:sales:regional-map", "type": "uses", "to": "field:sales:show-region"},
            {"from": "field:sales:region", "type": "comes_from", "to": "datasource:sales:orders"},
        ],
        "warnings": [],
    }
    source = root / "sources" / "tableau" / "sales.json"
    source.parent.mkdir(parents=True)
    source.write_text(json.dumps(payload), encoding="utf-8")


class McpRulesGeneratorCliTests(unittest.TestCase):
    def run_generator(
        self, root: Path, *arguments: str
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(root), *arguments],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_generates_workbook_and_isolated_dashboard_toml(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)

            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "[mcp_rules_generator] Generating workbook: Sales",
                result.stderr,
            )
            workbook_path = root / "mcp_rules" / "workbooks" / "sales.toml"
            executive_path = (
                root
                / "mcp_rules"
                / "dashboards"
                / "sales"
                / "executive.toml"
            )
            regional_path = executive_path.with_name("regional.toml")
            self.assertTrue(workbook_path.exists())
            self.assertTrue(executive_path.exists())
            self.assertTrue(regional_path.exists())

            executive = tomllib.loads(executive_path.read_text(encoding="utf-8"))
            regional = tomllib.loads(regional_path.read_text(encoding="utf-8"))
            workbook = tomllib.loads(workbook_path.read_text(encoding="utf-8"))
            self.assertEqual(executive["mcp_rules_version"], 2)
            self.assertEqual(executive["scope"]["id"], "dashboard:sales:executive")
            self.assertEqual(
                [item["id"] for item in executive["metrics"]],
                ["metric:sales:revenue"],
            )
            self.assertEqual(
                executive["metrics"][0]["calculation_ids"],
                ["calculation:sales:eligible-revenue"],
            )
            self.assertEqual(
                executive["metrics"][0]["formulas"], ["SUM([Revenue])"]
            )
            self.assertEqual(
                [item["id"] for item in executive["calculations"]],
                [
                    "calculation:sales:displayed-margin",
                    "calculation:sales:eligible-revenue",
                ],
            )
            self.assertEqual(
                executive["calculations"][0]["formula"], "[Revenue] / 100"
            )
            self.assertEqual(
                executive["calculations"][0]["classification"],
                "Row-level calculation",
            )
            self.assertEqual(executive["dimensions"], [])
            self.assertEqual(
                [item["id"] for item in regional["dimensions"]],
                ["field:sales:region"],
            )
            self.assertEqual(len(workbook["metrics"]), 1)
            self.assertEqual(len(workbook["dimensions"]), 1)
            self.assertNotIn(
                "metric:sales:unused-forecast",
                {item["id"] for item in workbook["metrics"]},
            )

    def test_emits_only_manual_business_rules(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            dashboard_manual = root / "manual" / "dashboards" / "executive.md"
            dashboard_manual.parent.mkdir(parents=True)
            dashboard_manual.write_text(
                """+++
id = "dashboard:sales:executive"
type = "dashboard"
business_rule_ids = ["business-rule:approved-revenue"]
+++

# Executive Overview
""",
                encoding="utf-8",
            )
            rule_manual = root / "manual" / "business-rules" / "approved-revenue.md"
            rule_manual.parent.mkdir(parents=True)
            rule_manual.write_text(
                """+++
id = "business-rule:approved-revenue"
type = "business_rule"
name = "Approved Revenue"
description = "Revenue is reported after finance approval."
+++

Use the approved posting date.
""",
                encoding="utf-8",
            )

            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            generated = tomllib.loads(
                (
                    root
                    / "mcp_rules"
                    / "dashboards"
                    / "sales"
                    / "executive.toml"
                ).read_text(encoding="utf-8")
            )
            workbook_generated = tomllib.loads(
                (root / "mcp_rules" / "workbooks" / "sales.toml").read_text(
                    encoding="utf-8"
                )
            )
            rules = {item["id"]: item for item in generated["rules"]}
            self.assertEqual(set(rules), {"business-rule:approved-revenue"})
            self.assertEqual(
                {item["id"] for item in workbook_generated["rules"]},
                {"business-rule:approved-revenue"},
            )
            manual = rules["business-rule:approved-revenue"]
            self.assertTrue(manual["enabled"])
            self.assertEqual(manual["source"], "manual")
            self.assertEqual(
                manual["statement"],
                "Revenue is reported after finance approval.",
            )

    def test_preserves_curation_and_applies_overrides_on_regeneration(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            first = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(first.returncode, 0, first.stderr)
            path = root / "mcp_rules" / "workbooks" / "sales.toml"
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
            payload["curation"] = {
                "description": "Finance-reviewed context.",
                "additional_instructions": ["Prefer the approved fiscal calendar."],
                "disabled_rule_ids": [],
                "overrides": [],
                "rules": [
                    {
                        "id": "curated-rule:sales:fiscal-calendar",
                        "name": "Fiscal calendar",
                        "statement": "Use the approved fiscal calendar.",
                        "enabled": True,
                    }
                ],
            }
            path.write_text(tomli_w.dumps(payload), encoding="utf-8")

            second = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(second.returncode, 0, second.stderr)
            regenerated_text = path.read_text(encoding="utf-8")
            regenerated = tomllib.loads(regenerated_text)
            self.assertEqual(regenerated["curation"], payload["curation"])
            rules = {item["id"]: item for item in regenerated["rules"]}
            self.assertEqual(
                rules["curated-rule:sales:fiscal-calendar"]["source"], "manual"
            )

            third = subprocess.run(
                [sys.executable, str(SCRIPT), str(root)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(third.returncode, 0, third.stderr)
            self.assertEqual(path.read_text(encoding="utf-8"), regenerated_text)

    def test_migrates_v1_protocol_and_discards_inferred_rule_curation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            first = self.run_generator(root)
            self.assertEqual(first.returncode, 0, first.stderr)

            protocol_path = root / "mcp_rules" / "protocol.toml"
            protocol = tomllib.loads(protocol_path.read_text(encoding="utf-8"))
            protocol["mcp_rules_version"] = 1
            protocol["protocol"]["instructions"].append("Keep this instruction.")
            protocol_path.write_text(tomli_w.dumps(protocol), encoding="utf-8")

            context_path = root / "mcp_rules" / "workbooks" / "sales.toml"
            context = tomllib.loads(context_path.read_text(encoding="utf-8"))
            context["mcp_rules_version"] = 1
            context["rules"].append(
                {
                    "id": "business-rule:sales:legacy-inferred",
                    "name": "Legacy inferred",
                    "statement": "Legacy inferred statement.",
                    "source": "inferred",
                    "enabled": False,
                    "evidence_ids": [],
                }
            )
            context["curation"] = {
                "description": "Reviewed context.",
                "additional_instructions": ["Keep curated guidance."],
                "disabled_rule_ids": ["business-rule:sales:legacy-inferred"],
                "overrides": [
                    {
                        "id": "business-rule:sales:legacy-inferred",
                        "statement": "Legacy override.",
                    }
                ],
                "rules": [
                    {
                        "id": "curated-rule:sales:approved",
                        "name": "Approved rule",
                        "statement": "Use the approved definition.",
                        "enabled": True,
                    }
                ],
            }
            context_path.write_text(tomli_w.dumps(context), encoding="utf-8")

            migrated = self.run_generator(root)

            self.assertEqual(migrated.returncode, 0, migrated.stderr)
            migrated_protocol = tomllib.loads(
                protocol_path.read_text(encoding="utf-8")
            )
            self.assertEqual(migrated_protocol["mcp_rules_version"], 2)
            self.assertIn(
                "Keep this instruction.", migrated_protocol["protocol"]["instructions"]
            )
            migrated_context = tomllib.loads(
                context_path.read_text(encoding="utf-8")
            )
            self.assertEqual(migrated_context["mcp_rules_version"], 2)
            self.assertEqual(migrated_context["curation"]["disabled_rule_ids"], [])
            self.assertEqual(migrated_context["curation"]["overrides"], [])
            self.assertEqual(
                [item["id"] for item in migrated_context["curation"]["rules"]],
                ["curated-rule:sales:approved"],
            )
            self.assertNotIn(
                "business-rule:sales:legacy-inferred",
                {item["id"] for item in migrated_context["rules"]},
            )

    def test_cli_can_generate_one_dashboard_scope(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)

            result = self.run_generator(
                root,
                "--scope",
                "dashboard",
                "--id",
                "dashboard:sales:regional",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rules_root = root / "mcp_rules"
            self.assertTrue(
                (rules_root / "dashboards" / "sales" / "regional.toml").exists()
            )
            self.assertFalse(
                (rules_root / "dashboards" / "sales" / "executive.toml").exists()
            )
            self.assertFalse((rules_root / "workbooks" / "sales.toml").exists())

    def test_check_detects_stale_context_without_rewriting_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            generated = self.run_generator(root)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            path = root / "mcp_rules" / "workbooks" / "sales.toml"
            before = path.read_text(encoding="utf-8")

            source_path = root / "sources" / "tableau" / "sales.json"
            source = json.loads(source_path.read_text(encoding="utf-8"))
            source["entities"][4]["name"] = "Recognized Revenue"
            source_path.write_text(json.dumps(source), encoding="utf-8")

            checked = self.run_generator(root, "--check")

            self.assertEqual(checked.returncode, 2)
            self.assertIn("stale MCP rule context", checked.stderr)
            self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_reports_orphaned_context_without_deleting_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            orphan = root / "mcp_rules" / "dashboards" / "sales" / "renamed.toml"
            orphan.parent.mkdir(parents=True)
            orphan.write_text("mcp_rules_version = 2\n", encoding="utf-8")

            result = self.run_generator(root)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Orphaned MCP rule context", result.stderr)
            self.assertIn(str(orphan), result.stderr)
            self.assertTrue(orphan.exists())

    def test_check_detects_protocol_changes_without_rewriting_contexts(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            generated = self.run_generator(root)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            context = root / "mcp_rules" / "workbooks" / "sales.toml"
            before = context.read_text(encoding="utf-8")
            protocol = root / "mcp_rules" / "protocol.toml"
            protocol_payload = tomllib.loads(protocol.read_text(encoding="utf-8"))
            protocol_payload["protocol"]["instructions"].append(
                "Apply the approved reporting timezone."
            )
            protocol.write_text(tomli_w.dumps(protocol_payload), encoding="utf-8")

            checked = self.run_generator(root, "--check")

            self.assertEqual(checked.returncode, 2)
            self.assertIn("stale MCP rule protocol", checked.stderr)
            self.assertEqual(context.read_text(encoding="utf-8"), before)

    def test_invalid_curation_fails_without_overwriting_the_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            generated = self.run_generator(root)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            path = root / "mcp_rules" / "workbooks" / "sales.toml"
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
            payload["curation"]["disabled_rule_ids"] = ["rule:does-not-exist"]
            path.write_text(tomli_w.dumps(payload), encoding="utf-8")
            before = path.read_text(encoding="utf-8")

            result = self.run_generator(root)

            self.assertEqual(result.returncode, 2)
            self.assertIn("unknown disabled rule IDs", result.stderr)
            self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_malformed_toml_fails_without_overwriting_the_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            generated = self.run_generator(root)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            path = root / "mcp_rules" / "workbooks" / "sales.toml"
            malformed = 'mcp_rules_version = 2\n[scope\nid = "broken"\n'
            path.write_text(malformed, encoding="utf-8")

            result = self.run_generator(root)

            self.assertEqual(result.returncode, 2)
            self.assertIn("invalid TOML", result.stderr)
            self.assertEqual(path.read_text(encoding="utf-8"), malformed)

    def test_check_rejects_edits_outside_curation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "knowledge"
            write_knowledge(root)
            generated = self.run_generator(root)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            path = root / "mcp_rules" / "workbooks" / "sales.toml"
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
            payload["metrics"][0]["name"] = "Edited outside curation"
            path.write_text(tomli_w.dumps(payload), encoding="utf-8")

            checked = self.run_generator(root, "--check")

            self.assertEqual(checked.returncode, 2)
            self.assertIn("generated MCP rule content differs", checked.stderr)


if __name__ == "__main__":
    unittest.main()
