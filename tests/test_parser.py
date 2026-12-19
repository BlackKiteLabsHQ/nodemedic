import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from unittest.mock import patch

from nodemedic.parser import WorkflowInputError, load_workflow


class ParserTests(unittest.TestCase):
    def test_loads_minimal_ui_workflow(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(json.dumps({"nodes": [], "links": []}), encoding="utf-8")
            workflow = load_workflow(path)
        self.assertEqual(workflow.nodes, ())
        self.assertEqual(workflow.links, ())

    def test_preserves_malformed_node_slot_entries_for_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(json.dumps({
                "nodes": [{"id": 1, "type": "A", "inputs": ["invalid"]}],
                "links": [],
            }), encoding="utf-8")
            workflow = load_workflow(path)
        self.assertEqual(workflow.nodes[0].inputs, ("invalid",))

    def test_rejects_api_prompt_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prompt.json"
            path.write_text(json.dumps({"1": {"class_type": "KSampler", "inputs": {}}}), encoding="utf-8")
            with self.assertRaises(WorkflowInputError):
                load_workflow(path)

    def test_invalid_json_has_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaises(WorkflowInputError):
                load_workflow(path)

    def test_excessive_json_nesting_raises_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deep.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            with patch("nodemedic.parser.json.loads", side_effect=RecursionError):
                with self.assertRaisesRegex(WorkflowInputError, "safe depth"):
                    load_workflow(path)

    def test_missing_file_raises_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(WorkflowInputError):
                load_workflow(Path(directory) / "does_not_exist.json")

    def test_rejects_missing_root_structure(self):
        with tempfile.TemporaryDirectory() as directory:
            # No "nodes" key at all.
            no_nodes = Path(directory) / "nonodes.json"
            no_nodes.write_text(json.dumps({"links": []}), encoding="utf-8")
            with self.assertRaises(WorkflowInputError):
                load_workflow(no_nodes)
            # "nodes" present but not a list.
            bad_nodes = Path(directory) / "badnodes.json"
            bad_nodes.write_text(json.dumps({"nodes": {}, "links": []}), encoding="utf-8")
            with self.assertRaises(WorkflowInputError):
                load_workflow(bad_nodes)


if __name__ == "__main__":
    unittest.main()
