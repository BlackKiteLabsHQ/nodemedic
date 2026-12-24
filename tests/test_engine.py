from contextlib import contextmanager
import json
import tempfile
import unittest
from pathlib import Path

from nodemedic.engine import analyze_workflow
from nodemedic.parser import WorkflowInputError, load_workflow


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

    def test_missing_source_node_is_reported(self):
        self.assertIn("NM302", self.codes({
            "nodes": [{"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],  # origin node 1 does not exist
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

    def test_conflicting_graph_links_to_single_input_slot_are_reported(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "Source", "inputs": [], "outputs": [{"links": [10, 11]}]},
                {"id": 2, "type": "Target", "inputs": [{"link": 10}], "outputs": []},
            ],
            "links": [
                [10, 1, 0, 2, 0, "IMAGE"],
                [11, 1, 0, 2, 0, "IMAGE"],
            ],
        })
        mismatches = [item for item in findings if item.code == "NM305" and item.link_id == 11]
        self.assertEqual(len(mismatches), 1)

    def test_malformed_node_slot_metadata_is_reported(self):
        self.assertIn("NM103", self.codes({
            "nodes": [{"id": 1, "type": "A", "inputs": ["bad"]}],
            "links": [],
        }))

    def test_object_form_link_is_not_accepted_in_root_graph(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "outputs": [{"links": [10]}]},
                {"id": 2, "type": "B", "inputs": [{"link": 10}]},
            ],
            "links": [{
                "id": 10, "origin_id": 1, "origin_slot": 0,
                "target_id": 2, "target_slot": 0, "type": "IMAGE",
            }],
        })
        nm301 = [item for item in findings if item.code == "NM301"]
        self.assertEqual(len(nm301), 1)
        self.assertIn("links[0]", nm301[0].json_path)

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

    def test_referenced_subgraph_definition_accepts_null_links(self):
        sub_id = "abababab-abab-4bab-8bab-abababababab"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_id, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": sub_id,
                "nodes": [{"id": 2, "type": "Inside", "inputs": [], "outputs": []}],
                "links": None,
                "inputNode": {},
                "outputNode": {},
            }]},
        })
        self.assertNotIn("NM402", {item.code for item in findings})

    def test_unreferenced_subgraph_definition_accepts_null_links(self):
        findings = self.analyze({
            "nodes": [],
            "links": [],
            "definitions": {"subgraphs": [{
                "id": "acacacac-acac-4cac-8cac-acacacacacac",
                "nodes": [{"id": 2, "type": "Inside", "inputs": [], "outputs": []}],
                "links": None,
                "inputNode": {},
                "outputNode": {},
            }]},
        })
        self.assertNotIn("NM402", {item.code for item in findings})

    def test_nested_definition_scope_does_not_leak_to_root_siblings(self):
        outer_id = "10101010-1010-4010-8010-101010101010"
        sibling_id = "20202020-2020-4020-8020-202020202020"
        private_id = "30303030-3030-4030-8030-303030303030"
        definitions = {"subgraphs": [
            {
                "id": outer_id,
                "nodes": [{"id": 10, "type": private_id, "inputs": [], "outputs": []}],
                "links": [],
                "definitions": {"subgraphs": [{
                    "id": private_id,
                    "nodes": [{"id": 11, "type": "PrivateLeaf", "inputs": [], "outputs": []}],
                    "links": [],
                    "inputNode": {},
                    "outputNode": {},
                }]},
                "inputNode": {},
                "outputNode": {},
            },
            {
                "id": sibling_id,
                "nodes": [{"id": 20, "type": private_id, "inputs": [], "outputs": []}],
                "links": [],
                "inputNode": {},
                "outputNode": {},
            },
        ]}
        for node_order in (
            [
                {"id": 1, "type": outer_id, "inputs": [], "outputs": []},
                {"id": 2, "type": sibling_id, "inputs": [], "outputs": []},
            ],
            [
                {"id": 2, "type": sibling_id, "inputs": [], "outputs": []},
                {"id": 1, "type": outer_id, "inputs": [], "outputs": []},
            ],
        ):
            with self.subTest(node_order=[node["id"] for node in node_order]):
                findings = self.analyze({
                    "nodes": node_order,
                    "links": [],
                    "definitions": definitions,
                })
                self.assertIn("NM403", {item.code for item in findings})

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

    def test_duplicate_subgraph_definitions_do_not_hide_first_definition_errors(self):
        sub_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        first = {
            "id": sub_id,
            "nodes": [{"id": 2, "type": "Source", "inputs": [], "outputs": []}],
            "links": [[99, 2, 0, 999, 0, "IMAGE"]],
            "inputNode": {},
            "outputNode": {},
        }
        second = {
            "id": sub_id.upper(),
            "nodes": [{"id": 3, "type": "Other", "inputs": [], "outputs": []}],
            "links": [],
            "inputNode": {},
            "outputNode": {},
        }
        findings = self.analyze({
            "nodes": [],
            "links": [],
            "definitions": {"subgraphs": [first, second]},
        })
        codes = [item.code for item in findings]
        self.assertIn("NM402", codes)
        self.assertIn("NM302", codes)

    def test_nested_subgraph_can_reference_sibling_definition_in_parent_scope(self):
        first_id = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
        sibling_id = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
        first = {
            "id": first_id,
            "nodes": [{"id": 3, "type": sibling_id, "inputs": [], "outputs": []}],
            "links": [],
            "inputNode": {},
            "outputNode": {},
        }
        sibling = {
            "id": sibling_id,
            "nodes": [{"id": 4, "type": "Leaf", "inputs": [], "outputs": []}],
            "links": [],
            "inputNode": {},
            "outputNode": {},
        }
        findings = self.analyze({
            "nodes": [{"id": 1, "type": first_id, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {"subgraphs": [first, sibling]},
        })
        self.assertEqual(findings, [])

    def test_subgraph_uuid_references_are_canonicalized(self):
        canonical = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        for reference in (canonical.upper(), canonical.replace("-", "")):
            with self.subTest(reference=reference):
                findings = self.analyze({
                    "nodes": [{"id": 1, "type": reference, "inputs": [], "outputs": []}],
                    "links": [],
                    "definitions": {"subgraphs": [{
                        "id": canonical,
                        "nodes": [{"id": 2, "type": "Inside", "inputs": [], "outputs": []}],
                        "links": [],
                        "inputNode": {},
                        "outputNode": {},
                    }]},
                })
                self.assertEqual(findings, [])

    def test_duplicate_link_ids_are_reported(self):
        self.assertIn("NM304", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, "IMAGE"], [7, 2, 0, 1, 0, "IMAGE"]],
        }))

    def test_duplicate_link_ids_across_graph_scopes_are_reported(self):
        self.assertIn("NM304", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
            "definitions": {"subgraphs": [{
                "id": "11111111-1111-4111-8111-111111111111",
                "nodes": [{"id": 3, "type": "C"}, {"id": 4, "type": "D"}],
                "links": [[7, 3, 0, 4, 0, "IMAGE"]],
                "inputNode": {},
                "outputNode": {},
            }]},
        }))

    def test_missing_node_type_is_reported(self):
        self.assertIn("NM202", self.codes({"nodes": [{"id": 1}], "links": []}))

    def test_empty_or_invalid_node_type_is_reported(self):
        self.assertIn("NM202", self.codes({
            "nodes": [{"id": 1, "type": ""}, {"id": 2, "type": 123}],
            "links": [],
        }))

    def test_non_object_node_entry_is_reported(self):
        self.assertIn("NM101", self.codes({"nodes": [1, 2], "links": []}))

    def test_invalid_link_id_is_reported(self):
        self.assertIn("NM301", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[True, 1, 0, 2, 0, "IMAGE"]],
        }))

    def test_invalid_link_endpoint_is_reported(self):
        self.assertIn("NM301", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[5, True, 0, 2, 0, "IMAGE"]],
        }))

    def test_invalid_slot_type_is_reported(self):
        self.assertIn("NM303", self.codes({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[5, 1, "0", 2, 0, "IMAGE"]],
        }))

    def test_invalid_output_link_references_is_reported(self):
        self.assertIn("NM103", self.codes({
            "nodes": [
                {"id": 1, "type": "A", "outputs": [{"links": "not-a-list"}]},
                {"id": 2, "type": "B"},
            ],
            "links": [],
        }))

    def test_unknown_fields_do_not_cause_failures(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "ClipLoader", "inputs": [], "outputs": [],
                 "widgets_values": ["a", 1],
                 "properties": {"Node name for SRGAN": ""},
                 "bogus_node_key": {"nested": True}},
                {"id": 2, "type": "VAELoader", "inputs": [], "outputs": []},
            ],
            "links": [],
            "extra_root_field": {"anything": [1, 2, 3]},
            "last_node_id": 2,
            "version": 0.4,
        })
        self.assertEqual(findings, [])

    # ---- node-side link-reference safety (malformed / unhashable values) ----

    def test_node_input_link_reference_unhashable_is_safe(self):
        # A list as a node-slot link id is unhashable: must not crash, must report.
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "inputs": [{"link": [9, 9]}]},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertIn("NM301", {item.code for item in findings})
        nm301 = [i for i in findings if i.code == "NM301"][0]
        self.assertEqual(nm301.severity.value, "error")
        self.assertEqual(nm301.json_path, "$.nodes[0].inputs[0].link")
        self.assertEqual(nm301.node_id, 1)

    def test_node_input_link_reference_malformed_is_safe(self):
        # Non-identifier but hashable (dict/float/bool) link ids are malformed.
        # None is the "no link" sentinel and is correctly skipped upstream.
        for bad_link in ({"x": 1}, 3.14, True):
            findings = self.analyze({
                "nodes": [
                    {"id": 1, "type": "A", "inputs": [{"link": bad_link}]},
                    {"id": 2, "type": "B", "inputs": []},
                ],
                "links": [[7, 1, 0, 2, 0, "IMAGE"]],
            })
            self.assertIn("NM301", {item.code for item in findings},
                          f"link {bad_link!r} should be NM301")

    def test_node_output_link_reference_unhashable_is_safe(self):
        # Unhashable entry inside an output slot's links array must not crash.
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "outputs": [{"links": [[1, 2]]}]},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertIn("NM301", {item.code for item in findings})
        nm301 = [i for i in findings if i.code == "NM301"][0]
        self.assertEqual(nm301.json_path, "$.nodes[0].outputs[0].links")
        self.assertEqual(nm301.node_id, 1)

    def test_node_output_link_reference_malformed_is_safe(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "outputs": [{"links": [{"x": 1}]}]},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertIn("NM301", {item.code for item in findings})

    # ---- sixth link field (link_type) validation ----

    def test_link_type_sixth_field_non_string_reported(self):
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, 42]],
        })
        self.assertIn("NM301", {item.code for item in findings})
        nm301 = [i for i in findings if i.code == "NM301" and "type" in i.title.lower()][0]
        self.assertEqual(nm301.severity.value, "error")
        self.assertEqual(nm301.json_path, "$.links[0][5]")
        self.assertEqual(nm301.link_id, 7)

    def test_link_type_sixth_field_null_allowed(self):
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, None]],
        })
        self.assertNotIn("NM301", {item.code for item in findings})

    def test_link_type_sixth_field_string_allowed(self):
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        self.assertNotIn("NM301", {item.code for item in findings})

    # ---- diagnostic context checks ----

    def test_invalid_link_reference_carries_full_context(self):
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": "A", "inputs": [{"link": [1, 2]}]},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        })
        nm301 = [i for i in findings if i.code == "NM301"][0]
        self.assertEqual(nm301.code, "NM301")
        self.assertEqual(nm301.severity.value, "error")
        self.assertEqual(nm301.json_path, "$.nodes[0].inputs[0].link")
        self.assertEqual(nm301.node_id, 1)
        self.assertIn("malformed link id", nm301.message)

    # ---- parser / engine root-structure boundary ----

    @contextmanager
    def _temp_workflow(self, payload):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            yield path

    def test_parser_rejects_non_dict_root(self):
        with self._temp_workflow([1, 2, 3]) as path:
            with self.assertRaisesRegex(WorkflowInputError, "The JSON root must be an object"):
                load_workflow(path)

    def test_parser_rejects_non_list_nodes(self):
        with self._temp_workflow({"nodes": "not-a-list", "links": []}) as path:
            with self.assertRaisesRegex(WorkflowInputError, "top-level 'nodes' array"):
                load_workflow(path)

    def test_parser_rejects_non_list_links(self):
        with self._temp_workflow({"nodes": [], "links": "not-a-list"}) as path:
            with self.assertRaisesRegex(WorkflowInputError, "top-level 'links' value must be an array"):
                load_workflow(path)

    def test_missing_root_links_defaults_to_empty_is_accepted(self):
        # A workflow with no top-level 'links' key is accepted: the parser
        # defaults missing links to an empty array and produces no diagnostics.
        findings = self.analyze({
            "nodes": [{"id": 1, "type": "A"}, {"id": 2, "type": "B"}],
        })
        self.assertEqual(findings, [])

    def test_boundary_valid_structure_gets_engine_diagnostic_not_parser_error(self):
        # Structurally valid workflow (parser accepts) but with a malformed link
        # reference: the engine must diagnose it (NM301), not the parser.
        with self._temp_workflow({
            "nodes": [
                {"id": 1, "type": "A", "inputs": [{"link": [1, 2]}]},
                {"id": 2, "type": "B", "inputs": []},
            ],
            "links": [[7, 1, 0, 2, 0, "IMAGE"]],
        }) as path:
            workflow = load_workflow(path)  # parser accepts: no exception
            findings = analyze_workflow(workflow)
            self.assertIn("NM301", {item.code for item in findings})

    def test_defect_in_one_subgraph_does_not_terminate_siblings(self):
        sub_good = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        sub_bad = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        findings = self.analyze({
            "nodes": [
                {"id": 1, "type": sub_good, "inputs": [], "outputs": []},
                {"id": 2, "type": sub_bad, "inputs": [], "outputs": []},
            ],
            "links": [],
            "definitions": {
                "subgraphs": [
                    {
                        "id": sub_good,
                        "nodes": [{"id": 3, "type": "Inside", "inputs": [], "outputs": []}],
                        "links": [],
                        "inputNode": {},
                        "outputNode": {},
                    },
                    {
                        "id": sub_bad,
                        "nodes": [],
                        "links": [],
                    },
                ]
            },
        })
        nm402 = [item for item in findings if item.code == "NM402"]
        self.assertEqual(len(nm402), 1, f"expected exactly one NM402, got {[item.code for item in findings]}")
        self.assertEqual(nm402[0].node_id, 2, "NM402 should reference the malformed definition's instance node")
        self.assertIn("definitions.subgraphs", nm402[0].json_path, "NM402 should carry subgraph scope context")

    def test_deeply_nested_subgraphs_three_levels(self):
        level_a = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        level_b = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        level_c = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": level_a, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {
                "subgraphs": [{
                    "id": level_a,
                    "nodes": [{"id": 2, "type": level_b, "inputs": [], "outputs": []}],
                    "links": [],
                    "definitions": {
                        "subgraphs": [{
                            "id": level_b,
                            "nodes": [{"id": 3, "type": level_c, "inputs": [], "outputs": []}],
                            "links": [],
                            "definitions": {
                                "subgraphs": [{
                                    "id": level_c,
                                    "nodes": [{"id": 4, "type": "Inside", "inputs": [], "outputs": []}],
                                    "links": [],
                                    "inputNode": {},
                                    "outputNode": {},
                                }]
                            },
                            "inputNode": {},
                            "outputNode": {},
                        }]
                    },
                    "inputNode": {},
                    "outputNode": {},
                }]
            },
        })
        self.assertEqual(findings, [])

    def test_indirect_recursive_subgraph_references_reported(self):
        sub_a = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        sub_b = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_a, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {
                "subgraphs": [{
                    "id": sub_a,
                    "nodes": [{"id": 2, "type": sub_b, "inputs": [], "outputs": []}],
                    "links": [],
                    "definitions": {
                        "subgraphs": [{
                            "id": sub_b,
                            "nodes": [{"id": 3, "type": sub_a, "inputs": [], "outputs": []}],
                            "links": [],
                            "inputNode": {},
                            "outputNode": {},
                        }]
                    },
                    "inputNode": {},
                    "outputNode": {},
                }]
            },
        })
        nm404 = [item for item in findings if item.code == "NM404"]
        self.assertEqual(len(nm404), 1, f"expected exactly one NM404, got {[item.code for item in findings]}")
        self.assertEqual(nm404[0].node_id, 3, "NM404 should reference the instance node inside the nested subgraph")
        self.assertIn("definitions.subgraphs", nm404[0].json_path, "NM404 should carry subgraph scope context")

    def test_comfyui_object_links_inside_subgraph_are_validated(self):
        sub_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_id, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {
                "subgraphs": [{
                    "id": sub_id,
                    "nodes": [
                        {"id": 2, "type": "Source", "inputs": [], "outputs": [{"links": [10]}]},
                        {"id": 3, "type": "Target", "inputs": [{"link": 10}], "outputs": []},
                    ],
                    "links": [{
                        "id": 10, "origin_id": 2, "origin_slot": 0,
                        "target_id": 3, "target_slot": 0, "type": "IMAGE",
                    }],
                    "inputNode": {},
                    "outputNode": {},
                }]
            },
        })
        self.assertEqual(findings, [], f"expected valid object-form subgraph link, got {findings}")

    def test_malformed_object_link_inside_subgraph_reported(self):
        sub_id = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_id, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {
                "subgraphs": [{
                    "id": sub_id,
                    "nodes": [{"id": 2, "type": "Inside", "inputs": [], "outputs": []}],
                    "links": [{"id": 10, "origin_id": 2, "origin_slot": 0}],
                    "inputNode": {},
                    "outputNode": {},
                }]
            },
        })
        nm301 = [item for item in findings if item.code == "NM301"]
        self.assertEqual(len(nm301), 1, f"expected one malformed object-link diagnostic, got {findings}")
        self.assertIn("links[0]", nm301[0].json_path)

    def test_malformed_link_inside_subgraph_reported(self):
        sub_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        findings = self.analyze({
            "nodes": [{"id": 1, "type": sub_id, "inputs": [], "outputs": []}],
            "links": [],
            "definitions": {
                "subgraphs": [{
                    "id": sub_id,
                    "nodes": [{"id": 2, "type": "Inside", "inputs": [], "outputs": []}],
                    "links": [[True, 2, 0, 3, 0, "IMAGE"]],
                    "inputNode": {},
                    "outputNode": {},
                }]
            },
        })
        nm301 = [item for item in findings if item.code == "NM301"]
        self.assertEqual(len(nm301), 1, f"expected exactly one NM301, got {[item.code for item in findings]}")
        self.assertIn("links[0]", nm301[0].json_path, "NM301 should point at the malformed link entry")

    def test_valid_subgraph_resolves_without_findings(self):
        wf = load_workflow(Path("tests/fixtures/valid_subgraph.json"))
        findings = analyze_workflow(wf)
        self.assertEqual(findings, [], f"expected clean subgraph, got {[item.code for item in findings]}")

    def test_missing_subgraph_definition_fixture_reports_nm401(self):
        wf = load_workflow(Path("tests/fixtures/missing_subgraph_definition.json"))
        findings = analyze_workflow(wf)
        nm401 = [item for item in findings if item.code == "NM401"]
        self.assertEqual(len(nm401), 1, f"expected exactly one NM401, got {[item.code for item in findings]}")
        self.assertEqual(nm401[0].node_id, 1, "NM401 should reference the instance node")
        self.assertIn("nodes[0].type", nm401[0].json_path, "NM401 should point at the instance node's type reference")

    def test_malformed_subgraph_definition_fixture_reports_nm402(self):
        wf = load_workflow(Path("tests/fixtures/malformed_subgraph_definition.json"))
        findings = analyze_workflow(wf)
        nm402 = [item for item in findings if item.code == "NM402"]
        self.assertEqual(len(nm402), 1, f"expected exactly one NM402, got {[item.code for item in findings]}")
        self.assertEqual(nm402[0].node_id, 1, "NM402 should reference the instance node")
        self.assertIn("definitions.subgraphs", nm402[0].json_path, "NM402 should carry subgraph scope context")

    def test_recursive_subgraph_fixture_reports_nm404(self):
        wf = load_workflow(Path("tests/fixtures/recursive_subgraph.json"))
        findings = analyze_workflow(wf)
        nm404 = [item for item in findings if item.code == "NM404"]
        self.assertEqual(len(nm404), 1, f"expected exactly one NM404, got {[item.code for item in findings]}")
        self.assertEqual(nm404[0].node_id, 2, "NM404 should reference the instance node inside the recursive subgraph")
        self.assertIn("definitions.subgraphs", nm404[0].json_path, "NM404 should carry subgraph scope context")


if __name__ == "__main__":
    unittest.main()
