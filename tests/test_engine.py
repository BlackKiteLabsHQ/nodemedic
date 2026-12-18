import json
import tempfile
import unittest
from pathlib import Path

from nodemedic.engine import analyze_workflow
from nodemedic.parser import load_workflow


class EngineTests(unittest.TestCase):
    def analyze(self, payload):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            return analyze_workflow(load_workflow(path))

    def codes(self, payload):
        return {item.code for item in self.analyze(payload)}

    def test_duplicate_node_ids_are_reported(self):
        self.assertIn("NM201", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 1, "type": "B"}],
            "links": [],
        }))

    def test_duplicate_node_ids_across_graph_scopes_are_reported(self):
        self.assertIn("NM201", self.codes({
            "nodes": [{"id": 12, "type": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
                "nodes": [{"id": 12, "type": "Inside"}],
                "links": [],
                "inputNode": {},
                "outputNode": {},
            }]},
        }))

    def test_invalid_node_id_has_distinct_code(self):
        self.assertIn("NM203", self.codes({"nodes": [{"id": True}], "links": []}))

    def test_missing_link_endpoint_is_reported(self):
        self.assertIn("NM302", self.codes({
            "nodes": [{"id": 1, "type": "A"}],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        }))

    def test_malformed_link_is_reported(self):
        self.assertIn("NM301", self.codes({"nodes": [], "links": [[1, 2]]}))

    def test_out_of_range_slots_are_reported_when_slot_metadata_exists(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "outputs": []},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertIn("NM303", {item.code for item in findings})

    def test_inconsistent_node_link_references_are_reported(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "outputs": [{"links": []}]},
                {"id": 2, "type": "B", "inputs": [{"link": None}]},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertIn("NM305", {item.code for item in findings})

    def test_malformed_node_slot_metadata_is_reported(self):
        self.assertIn("NM103", self.codes({
            "nodes": [{"id": 1, "type": "A", "inputs": ["bad"]}],
            "links": [],
        }))

    def test_subgraph_instance_resolves_and_boundary_pseudo_nodes_are_valid(self):
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "11111111-1111-4111-8111-111111111111"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "11111111-1111-4111-8111-111111111111",
                "nodes": [{"id": 2, "type": "Inside"}],
                "links": [[10, 2, 0, -20, 0, "IMAGE"]],
                "inputNode": {},
                "outputNode": {},
            }]},
        })
        self.assertNotIn("NM401", {item.code for item in findings})
        self.assertNotIn("NM302", {item.code for item in findings})

    def test_missing_root_subgraph_definition_is_reported(self):
        self.assertIn("NM401", self.codes({
            "nodes": [{"id": 1, "type": "22222222-2222-4222-8222-222222222222"}],
            "links": [],
        }))

    def test_missing_nested_subgraph_definition_is_reported(self):
        self.assertIn("NM403", self.codes({
            "nodes": [{"id": 1, "type": "33333333-3333-4333-8333-333333333333"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "33333333-3333-4333-8333-333333333333",
                "nodes": [{"id": 2, "type": "44444444-4444-4444-8444-444444444444"}],
                "links": [],
                "inputNode": {},
                "outputNode": {},
            }]},
        }))

    def test_nested_subgraphs_are_recursively_validated(self):
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "33333333-3333-4333-8333-333333333333"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "33333333-3333-4333-8333-333333333333",
                "nodes": [{"id": 2, "type": "55555555-5555-4555-8555-555555555555"}],
                "links": [],
                "definitions": {"subgraphs": [{
                    "id": "55555555-5555-4555-8555-555555555555",
                    "nodes": [{"id": 3, "type": "Inside"}],
                    "links": [],
                    "inputNode": {},
                    "outputNode": {},
                }]},
                "inputNode": {},
                "outputNode": {},
            }]},
        })
        self.assertNotIn("NM403", {item.code for item in findings})

    def test_subgraph_definition_requires_boundary_metadata(self):
        self.assertIn("NM402", self.codes({
            "nodes": [{"id": 1, "type": "77777777-7777-4777-8777-777777777777"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "77777777-7777-4777-8777-777777777777",
                "nodes": [],
                "links": [],
            }]},
        }))

    def test_unreferenced_subgraph_definitions_are_still_validated(self):
        self.assertIn("NM302", self.codes({
            "nodes": [],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "88888888-8888-4888-8888-888888888888",
                "nodes": [{"id": 9, "type": "Inside"}],
                "links": [[3, 9, 0, 10, 0, "IMAGE"]],
                "inputNode": {},
                "outputNode": {},
            }]},
        }))

    def test_recursive_subgraph_reference_is_reported_without_recursing_forever(self):
        self.assertIn("NM404", self.codes({
            "nodes": [{"id": 1, "type": "66666666-6666-4666-8666-666666666666"}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "66666666-6666-4666-8666-666666666666",
                "nodes": [{"id": 2, "type": "66666666-6666-4666-8666-666666666666"}],
                "links": [],
                "inputNode": {},
                "outputNode": {},
            }]},
        }))

    def test_nested_subgraph_definition_resolves_cleanly(self):
        # A subgraph instance referencing a definition nested inside its parent
        # definition must resolve with no diagnostics (regression: NM403 false positive).
        sub_a = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        sub_b = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_a}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": sub_a,
                "nodes": [{"id": 2, "type": sub_b}],
                "links": [],
                "definitions": {"subgraphs": [{
                    "id": sub_b,
                    "nodes": [{"id": 3, "type": "Inside"}],
                    "links": [],
                    "inputNode": {},
                    "outputNode": {},
                }]},
                "inputNode": {},
                "outputNode": {},
            }]},
        })
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
