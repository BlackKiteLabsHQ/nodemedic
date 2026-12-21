"""M9 corpus regression tests.

The baseline is maintainer-authored and is not an independent accuracy
assessment. Assertions compare exact stable diagnostic fields rather than
only codes or counts. Analyzer source (src/nodemedic/) remains frozen.

M9 committed corpus: six synthetic maintainer-authored fixtures.
External Comfyroll validation is supplementary evidence only; its contents
remain outside the repository.
"""
import contextlib
import io
import json
import re
import unittest
from datetime import datetime
from pathlib import Path

from nodemedic.cli import main

BASE = Path("tests/fixtures/m9")
EXPECTED_RESULTS_PATH = Path("tests/expected-results-m9.json")
EXTERNAL_VALIDATION_PATH = Path("tests/m9-external-validation.json")
API_PROMPT_NEGATIVE = Path("tests/fixtures/workflows/unsupported/api_format.json")
DIAGNOSTIC_FIELDS = (
    "code", "severity", "title", "message", "json_path", "node_id", "link_id"
)

with open(EXPECTED_RESULTS_PATH, encoding="utf-8") as _fh:
    EXPECTED_RESULTS = json.load(_fh)

with open(EXTERNAL_VALIDATION_PATH, encoding="utf-8") as _fh:
    EXTERNAL_VALIDATION = json.load(_fh)


def _run_check(fixture_path: Path):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = main(["check", str(fixture_path), "--format", "json"])
    return code, json.loads(stdout.getvalue())


def _validate_baseline_schema(entry: dict):
    """Validate the complete expected-result contract before running a fixture."""
    required_strings = (
        "fixture_id", "file", "category", "disposition", "rationale",
        "review_status", "expected_workflow_status",
    )
    for field in required_strings:
        assert field in entry, f"missing required field: {field}"
        assert isinstance(entry[field], str), f"{field} must be str"

    exit_code = entry.get("expected_exit_code")
    assert isinstance(exit_code, int) and not isinstance(exit_code, bool), (
        "expected_exit_code must be an integer (not bool)"
    )
    assert exit_code in (0, 1, 3), f"unsupported expected exit code: {exit_code}"
    assert entry["expected_workflow_status"] in ("clean", "issues_found", "not_analyzed")
    assert entry["disposition"] in ("matches", "mismatch", "indeterminate")

    codes = entry.get("expected_diagnostic_codes")
    assert isinstance(codes, list), "expected_diagnostic_codes must be a list"
    assert all(isinstance(code, str) for code in codes), "diagnostic codes must be strings"

    diagnostics = entry.get("expected_diagnostics")
    assert isinstance(diagnostics, list), "expected_diagnostics must be a list"
    for index, diagnostic in enumerate(diagnostics):
        assert isinstance(diagnostic, dict), f"expected_diagnostics[{index}] must be an object"
        for field in DIAGNOSTIC_FIELDS:
            assert field in diagnostic, f"expected_diagnostics[{index}] missing {field}"
        for field in ("code", "severity", "title", "message"):
            assert isinstance(diagnostic[field], str), (
                f"expected_diagnostics[{index}].{field} must be a string"
            )
        for field in ("json_path",):
            assert diagnostic[field] is None or isinstance(diagnostic[field], str), (
                f"expected_diagnostics[{index}].{field} must be str or None"
            )
        for field in ("node_id", "link_id"):
            value = diagnostic[field]
            assert value is None or (
                isinstance(value, (str, int)) and not isinstance(value, bool)
            ), f"expected_diagnostics[{index}].{field} must be str, int or None"

    assert [item["code"] for item in diagnostics] == codes, (
        "expected_diagnostic_codes must exactly match ordered expected_diagnostics codes"
    )

    expected_error = entry.get("expected_analysis_error")
    assert "expected_analysis_error" in entry, "expected_analysis_error is required"
    assert expected_error is None or isinstance(expected_error, dict), (
        "expected_analysis_error must be an object or None"
    )
    assert expected_error is None, (
        "M9 corpus fixtures must be analyzable saved UI workflows; "
        "analysis-error fixtures belong in a separate negative-input test"
    )

    assert entry["review_status"] == "maintainer_authored"
    assert entry.get("independent_reviewer") == "pending"
    assert "reviewed_by" not in entry
    assert "review_date" not in entry


def _validate_external_validation_schema(evidence: dict):
    """Validate external Comfyroll evidence metadata and aggregate consistency."""
    required_strings = (
        "source_repository", "source_branch", "source_commit_sha",
        "retrieval_timestamp", "evidence_role",
    )
    for field in required_strings:
        assert field in evidence, f"external validation missing required field: {field}"
        assert isinstance(evidence[field], str) and evidence[field].strip(), (
            f"external validation field {field} must be a non-empty string"
        )

    assert re.fullmatch(r"[0-9a-f]{40}", evidence["source_commit_sha"]), (
        "source_commit_sha must be a 40-character lowercase hexadecimal SHA"
    )
    try:
        timestamp = datetime.fromisoformat(evidence["retrieval_timestamp"])
    except ValueError as exc:
        raise AssertionError("retrieval_timestamp must be an ISO 8601 timestamp") from exc
    assert timestamp.tzinfo is not None and timestamp.utcoffset() is not None, (
        "retrieval_timestamp must include an explicit UTC offset"
    )

    for field in ("contents_embedded", "redistributed"):
        assert field in evidence, f"external validation missing required Boolean: {field}"
        assert isinstance(evidence[field], bool), f"{field} must be Boolean"
        assert evidence[field] is False, f"{field} must remain false for external workflows"

    environment = evidence.get("environment")
    assert isinstance(environment, dict), "external validation 'environment' must be an object"
    for field in ("nodemedic_version", "python_version", "operating_system"):
        value = environment.get(field)
        assert isinstance(value, str) and value.strip(), (
            f"environment.{field} must be a non-empty string"
        )

    int_fields = (
        "total_workflows", "successfully_analysed", "clean_workflows",
        "workflows_with_diagnostics", "parser_failures_or_crashes",
    )
    for field in int_fields:
        value = evidence.get(field)
        assert isinstance(value, int) and not isinstance(value, bool) and value >= 0, (
            f"external validation field {field} must be a non-negative integer"
        )

    assert evidence["total_workflows"] == (
        evidence["successfully_analysed"] + evidence["parser_failures_or_crashes"]
    ), "total_workflows must reconcile with analysed workflows and parser failures"

    workflows = evidence.get("workflows")
    assert isinstance(workflows, list) and len(workflows) == evidence["successfully_analysed"], (
        "workflow entries must reconcile with successfully_analysed"
    )
    filenames = []
    clean_count = 0
    diagnostic_workflow_count = 0
    for index, wf in enumerate(workflows):
        assert isinstance(wf, dict), f"workflows[{index}] must be an object"
        required = (
            "filename", "nodes", "links", "exit_code",
            "analysis_status", "diagnostic_count", "duration_seconds",
        )
        for field in required:
            assert field in wf, f"workflows[{index}] missing field: {field}"

        filename = wf["filename"]
        assert isinstance(filename, str) and filename.strip(), (
            f"workflows[{index}].filename must be a non-empty string"
        )
        filenames.append(filename)

        for field in ("nodes", "links", "exit_code", "diagnostic_count"):
            value = wf[field]
            assert isinstance(value, int) and not isinstance(value, bool) and value >= 0, (
                f"workflows[{index}].{field} must be a non-negative integer"
            )
        duration = wf["duration_seconds"]
        assert isinstance(duration, (int, float)) and not isinstance(duration, bool) and duration >= 0, (
            f"workflows[{index}].duration_seconds must be a non-negative number"
        )

        status = wf["analysis_status"]
        assert status in ("clean", "issues_found"), (
            f"workflows[{index}].analysis_status must be clean or issues_found"
        )
        if status == "clean":
            clean_count += 1
            assert wf["diagnostic_count"] == 0 and wf["exit_code"] == 0, (
                f"workflows[{index}] clean status conflicts with diagnostics or exit code"
            )
        else:
            diagnostic_workflow_count += 1
            assert wf["diagnostic_count"] > 0 and wf["exit_code"] == 1, (
                f"workflows[{index}] issues_found status conflicts with diagnostics or exit code"
            )

    assert len(filenames) == len(set(filenames)), "workflow filenames must be unique"
    assert clean_count == evidence["clean_workflows"], "clean_workflows does not match per-workflow results"
    assert diagnostic_workflow_count == evidence["workflows_with_diagnostics"], (
        "workflows_with_diagnostics does not match per-workflow results"
    )
    assert clean_count + diagnostic_workflow_count == evidence["successfully_analysed"]


def _validate_visual_and_structural_evidence(evidence: dict):
    """Validate the supplementary visual-open and Modular structural evidence."""
    source_sha = evidence["source_commit_sha"]
    workflows = evidence["workflows"]
    workflow_names = {item["filename"] for item in workflows}

    visual = evidence.get("comfyui_visual_validation")
    assert isinstance(visual, dict), "comfyui_visual_validation must be an object"
    assert visual.get("performed_by") == "repository_owner"
    assert visual.get("date") == "2026-12-21"
    assert visual.get("source_commit_sha") == source_sha
    assert visual.get("workflow_count") == evidence["total_workflows"] == 6
    assert isinstance(visual.get("method"), str) and visual["method"].strip()
    assert isinstance(visual.get("result"), str) and visual["result"].strip()
    assert visual.get("comfyui_version") == "not_recorded"
    assert visual.get("execution_tested") is False
    assert workflow_names == {
        "Comfyroll_Advanced_Template_v2.json",
        "Comfyroll_Intermediate_Template_v2.json",
        "Comfyroll_Modular_Template.json",
        "Comfyroll_Modular_Template_v2.json",
        "Comfyroll_Pro_Template.json",
        "Comfyroll_Simple_Template_v2.json",
    }, "visual-open evidence must cover the six recorded external workflows"

    investigation = evidence.get("modular_workflow_structural_investigation")
    assert isinstance(investigation, dict), (
        "modular_workflow_structural_investigation must be an object"
    )
    assert investigation.get("source_commit_sha") == source_sha
    assert investigation.get("files") == [
        "Comfyroll_Modular_Template.json",
        "Comfyroll_Modular_Template_v2.json",
    ]
    findings = investigation.get("common_findings")
    assert isinstance(findings, list) and len(findings) == 2
    by_id = {item.get("link_id"): item for item in findings if isinstance(item, dict)}
    assert set(by_id) == {578, 1839}, "both diagnosed serialized link IDs are required"

    stale = by_id[578]
    assert stale.get("serialized_record") == [578, 39, 0, 223, 1, "LATENT"]
    assert stale.get("missing_endpoint_node_ids") == [39]
    assert stale.get("target_node_id") == 223
    assert stale.get("target_socket") == "latent2"
    assert stale.get("target_socket_references_link_id") == 2698
    assert stale.get("active_connection_record") == [2698, 964, 0, 223, 1, "LATENT"]
    assert isinstance(stale.get("interpretation"), str) and stale["interpretation"].strip()

    orphan = by_id[1839]
    assert orphan.get("serialized_record") == [1839, 615, 0, 631, 1, "PIPE_LINE"]
    assert orphan.get("missing_endpoint_node_ids") == [615, 631]
    assert orphan.get("surviving_socket_references") is False
    assert isinstance(orphan.get("interpretation"), str) and orphan["interpretation"].strip()

    for field in ("diagnostic_interpretation", "visual_open_observation", "disposition"):
        assert isinstance(investigation.get(field), str) and investigation[field].strip(), (
            f"modular structural investigation requires {field}"
        )
    assert investigation.get("execution_tested") is False
    assert investigation.get("external_workflow_contents_embedded") is False
    assert investigation.get("external_workflow_contents_redistributed") is False

    # The structural review is supplementary evidence about the same pinned
    # source; it must not silently become a corpus or execution claim.
    assert evidence["evidence_role"] == "supplementary"
    assert evidence["contents_embedded"] is False
    assert evidence["redistributed"] is False
    assert visual["execution_tested"] is False
    assert investigation["execution_tested"] is False


class TestM9Corpus(unittest.TestCase):
    """Exact regression assertions for each maintainer-authored fixture."""

    def _assert_fixture(self, entry: dict):
        _validate_baseline_schema(entry)
        path = Path(entry["file"])
        self.assertTrue(path.exists(), f"fixture missing: {path}")

        before = path.read_bytes()
        code, payload = _run_check(path)
        self.assertEqual(before, path.read_bytes(), f"input file modified: {path}")

        self.assertEqual(code, entry["expected_exit_code"])
        self.assertEqual(payload["analysis_status"], "completed")
        self.assertEqual(payload["workflow_status"], entry["expected_workflow_status"])
        self.assertIsNone(payload["analysis_error"])

        observed = payload.get("diagnostics", [])
        expected = entry["expected_diagnostics"]
        self.assertEqual(len(observed), len(expected), "diagnostic count mismatch")
        observed_projection = [
            {field: diagnostic.get(field) for field in DIAGNOSTIC_FIELDS}
            for diagnostic in observed
        ]
        self.assertEqual(
            observed_projection,
            expected,
            f"exact diagnostic mismatch for {entry['fixture_id']}",
        )
        self.assertEqual(
            [diagnostic["code"] for diagnostic in observed],
            entry["expected_diagnostic_codes"],
        )

        summary = payload["summary"]
        expected_counts = {
            "total": len(expected),
            "errors": sum(item["severity"] == "error" for item in expected),
            "warnings": sum(item["severity"] == "warning" for item in expected),
            "info": sum(item["severity"] == "info" for item in expected),
        }
        self.assertEqual(summary, expected_counts, "diagnostic summary mismatch")

    def test_m9_01_clean_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[0])

    def test_m9_02_warning_link(self):
        self._assert_fixture(EXPECTED_RESULTS[1])

    def test_m9_03_missing_node(self):
        self._assert_fixture(EXPECTED_RESULTS[2])

    def test_m9_05_nested_subgraph(self):
        self._assert_fixture(EXPECTED_RESULTS[3])

    def test_m9_06_large_workflow(self):
        self._assert_fixture(EXPECTED_RESULTS[4])

    def test_m9_07_clean_multi_link(self):
        self._assert_fixture(EXPECTED_RESULTS[5])

    def test_nested_subgraph_boundary_mapping(self):
        """Guard the fixture's internal and root-level subgraph boundary wiring."""
        with open(BASE / "m9-05-nested-subgraph.json", encoding="utf-8") as handle:
            workflow = json.load(handle)

        root_nodes = {node["id"]: node for node in workflow["nodes"]}
        root_links = workflow["links"]
        instance = root_nodes[2]
        self.assertEqual(instance["type"], "550e8400-e29b-41d4-a716-446655440000")
        self.assertEqual(instance["inputs"], [{"name": "model", "type": "MODEL", "link": 1}])
        self.assertEqual(instance["outputs"], [{"name": "LATENT", "type": "LATENT", "links": [2]}])
        self.assertIn([1, 1, 0, 2, 0, "MODEL"], root_links)
        self.assertIn([2, 2, 0, 4, 0, "LATENT"], root_links)
        self.assertIn([3, 3, 0, 4, 1, "VAE"], root_links)
        self.assertEqual(root_nodes[4]["inputs"][0]["link"], 2)

        definition = workflow["definitions"]["subgraphs"][0]
        self.assertEqual(definition["inputs"], [{"name": "model", "type": "MODEL", "linkIds": [4]}])
        self.assertEqual(definition["outputs"], [{"name": "latent", "type": "LATENT", "linkIds": [5]}])
        self.assertEqual(definition["inputNode"]["id"], -10)
        self.assertEqual(definition["inputNode"]["outputs"][0]["links"], [4])
        self.assertEqual(definition["outputNode"]["id"], -20)
        self.assertEqual(definition["outputNode"]["inputs"][0]["link"], 5)
        self.assertEqual(definition["links"], [
            [4, -10, 0, 5, 0, "MODEL"],
            [5, 5, 0, -20, 0, "LATENT"],
        ])
        internal_node = definition["nodes"][0]
        self.assertEqual(internal_node["type"], "KSampler")
        self.assertEqual(internal_node["inputs"][0]["link"], 4)
        self.assertEqual(internal_node["outputs"][0]["links"], [5])

    def test_api_prompt_negative_input(self):
        """API prompt JSON is rejected as a non-saved-UI-workflow input error."""
        self.assertTrue(API_PROMPT_NEGATIVE.exists())
        code, payload = _run_check(API_PROMPT_NEGATIVE)
        self.assertEqual(code, 3)
        self.assertEqual(payload["analysis_status"], "failed")
        self.assertEqual(payload["workflow_status"], "not_analyzed")
        self.assertEqual(payload["diagnostics"], [])
        self.assertEqual(payload["format"], "api_prompt")
        self.assertEqual(
            payload["analysis_error"],
            {
                "type": "input_error",
                "message": "API prompt JSON is not supported in v0.2; support is under "
                           "evaluation (M10-C).",
                "file": str(API_PROMPT_NEGATIVE),
            },
        )

    def test_scan_m9_directory(self):
        from nodemedic.cli import main as scan_main

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = scan_main(["scan", str(BASE), "--format", "json"])
        payload = json.loads(stdout.getvalue())

        self.assertEqual(code, 1)
        self.assertEqual(payload["batch_status"], "completed")
        self.assertEqual(payload["summary"]["total_files"], 6)

        files = {Path(item["file"]).name: item for item in payload["files"]}
        expected_exit = {
            "m9-01-clean-workflow.json": 0,
            "m9-02-warning-link.json": 0,
            "m9-03-missing-node.json": 1,
            "m9-05-nested-subgraph.json": 0,
            "m9-06-large-workflow.json": 0,
            "m9-07-clean-multi-link.json": 0,
        }
        self.assertEqual(set(files), set(expected_exit))
        for name, expected_code in expected_exit.items():
            self.assertEqual(files[name]["exit_code"], expected_code, name)

    def test_external_validation_evidence_schema(self):
        """Verify the recorded external Comfyroll validation evidence metadata."""
        _validate_external_validation_schema(EXTERNAL_VALIDATION)
        _validate_visual_and_structural_evidence(EXTERNAL_VALIDATION)

        # Confirm the evidence is recorded as supplementary, not as a committed corpus.
        self.assertEqual(EXTERNAL_VALIDATION["evidence_role"], "supplementary")
        self.assertIs(EXTERNAL_VALIDATION["contents_embedded"], False,
                      "external validation must explicitly prohibit embedded workflow contents")
        self.assertIs(EXTERNAL_VALIDATION["redistributed"], False,
                      "external validation must explicitly prohibit redistribution")


if __name__ == "__main__":
    unittest.main()
