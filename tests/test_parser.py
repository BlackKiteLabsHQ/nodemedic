import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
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

    def test_json_decoder_recursion_error_becomes_controlled_input_error(self):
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


class TestFormatDetectionPublicPath(unittest.TestCase):
    """Format detection exercised through the public load_workflow() path."""

    def _write(self, directory: str, name: str, content: Any) -> Path:
        path = Path(directory) / name
        if isinstance(content, str):
            path.write_text(content, encoding="utf-8")
        else:
            path.write_text(json.dumps(content), encoding="utf-8")
        return path

    def test_format_saved_ui_workflow_via_public_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "workflow.json", {"nodes": [], "links": []})
            workflow = load_workflow(path)
        self.assertEqual(workflow.format, "saved_ui_workflow")

    def test_format_api_prompt_rejected_with_api_prompt_label(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(
                directory, "prompt.json",
                {"1": {"class_type": "KSampler", "inputs": {}}},
            )
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "api_prompt")
        self.assertIn("expected a top-level 'nodes' array", str(ctx.exception))

    def test_format_unknown_json_rejected_with_unknown_label(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "unknown.json", {"foo": "bar"})
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")

    def test_format_malformed_json_rejected_with_unknown_label(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "broken.json", "{")
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")

    def test_format_non_dict_root_rejected_with_unknown_label(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "array.json", [1, 2, 3])
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")

    def test_format_non_dict_root_message_preserved(self):
        """Non-dict root: v0.1 error message preserved, format=unknown."""
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "array.json", [1, 2, 3])
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")
        self.assertEqual(str(ctx.exception), "The JSON root must be an object.")

    def test_format_missing_nodes_message_preserved(self):
        """Missing nodes: v0.1 error message preserved, format=unknown."""
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "nonodes.json", {"links": []})
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")
        self.assertEqual(
            str(ctx.exception),
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
        )

    def test_format_non_list_nodes_message_preserved(self):
        """Non-list nodes: v0.1 error message preserved, format=unknown."""
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "badnodes.json", {"nodes": "not-a-list", "links": []})
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")
        self.assertEqual(
            str(ctx.exception),
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
        )

    def test_format_empty_object_rejected_with_unknown_label(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "empty.json", {})
            with self.assertRaises(WorkflowInputError) as ctx:
                load_workflow(path)
        self.assertEqual(ctx.exception.format, "unknown")
        self.assertEqual(
            str(ctx.exception),
            "Not a supported ComfyUI UI workflow: expected a top-level 'nodes' array.",
        )

    def test_api_prompt_requires_class_type_and_inputs(self):
        """Positive and negative API prompt detection via public path.

        Credible API prompt: every entry is string-keyed, each value is a dict
        with non-empty string class_type and dict inputs.
        """
        cases = [
            # (content, expected_format)
            ({"1": {"class_type": "KSampler", "inputs": {}}}, "api_prompt"),
            ({"2": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "model.safetensors"}}}, "api_prompt"),
            # Empty object — not API prompt
            ({}, "unknown"),
            # Value is not a dict
            ({"1": "not-a-node"}, "unknown"),
            # Missing class_type
            ({"1": {"inputs": {}}}, "unknown"),
            # class_type is not a string
            ({"1": {"class_type": 123, "inputs": {}}}, "unknown"),
            # class_type is empty string
            ({"1": {"class_type": "", "inputs": {}}}, "unknown"),
            # Missing inputs
            ({"1": {"class_type": "KSampler"}}, "unknown"),
            # inputs is not a dict
            ({"1": {"class_type": "KSampler", "inputs": []}}, "unknown"),
            # inputs is a string
            ({"1": {"class_type": "KSampler", "inputs": "not-a-mapping"}}, "unknown"),
            # Mixed metadata — one entry is not a node object
            ({"1": {"class_type": "KSampler", "inputs": {}}, "meta": "not-a-node"}, "unknown"),
        ]
        for content, expected_format in cases:
            with tempfile.TemporaryDirectory() as directory:
                path = self._write(directory, f"case.json", content)
                try:
                    workflow = load_workflow(path)
                    actual_format = workflow.format
                except WorkflowInputError as exc:
                    actual_format = exc.format
            self.assertEqual(
                actual_format, expected_format,
                f"Content {content!r}: expected format {expected_format}, got {actual_format}"
            )


if __name__ == "__main__":
    unittest.main()


class TestInputSizeLimit(unittest.TestCase):
    def test_oversized_input_rejected(self):
        import tempfile, os
        from pathlib import Path
        from nodemedic.parser import load_workflow, WorkflowInputError, MAX_INPUT_BYTES
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "big.json"
            p.write_bytes(b"{" + b" " * (MAX_INPUT_BYTES + 1) + b"}")
            with self.assertRaises(WorkflowInputError):
                load_workflow(p)


class TestParserResourceLimits(unittest.TestCase):
    def _load_document(self, document):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            return load_workflow(path)

    def test_json_depth_limit_is_enforced(self):
        from nodemedic import parser
        document = {"nodes": [], "links": [], "extra": [[[[0]]]]}
        with patch.object(parser, "MAX_JSON_DEPTH", 3):
            with self.assertRaisesRegex(WorkflowInputError, "maximum depth"):
                self._load_document(document)

    def test_total_node_limit_is_enforced(self):
        from nodemedic import parser
        document = {"nodes": [{"id": 1}, {"id": 2}], "links": []}
        with patch.object(parser, "MAX_TOTAL_NODES", 1):
            with self.assertRaisesRegex(WorkflowInputError, "maximum of 1 nodes"):
                self._load_document(document)

    def test_total_link_limit_is_enforced(self):
        from nodemedic import parser
        document = {"nodes": [], "links": [[1, 1, 0, 2, 0, "x"], [2, 1, 0, 2, 0, "x"]]}
        with patch.object(parser, "MAX_TOTAL_LINKS", 1):
            with self.assertRaisesRegex(WorkflowInputError, "maximum of 1 links"):
                self._load_document(document)

    def test_subgraph_depth_limit_is_enforced(self):
        from nodemedic import parser
        document = {
            "nodes": [], "links": [],
            "definitions": {"subgraphs": [{
                "id": "a", "nodes": [], "links": [],
                "definitions": {"subgraphs": [{"id": "b"}]},
            }]},
        }
        with patch.object(parser, "MAX_SUBGRAPH_DEPTH", 1):
            with self.assertRaisesRegex(WorkflowInputError, "maximum subgraph depth"):
                self._load_document(document)

    def test_total_subgraph_limit_is_enforced(self):
        from nodemedic import parser
        document = {"nodes": [], "links": [], "definitions": {"subgraphs": [{"id": "a"}, {"id": "b"}]}}
        with patch.object(parser, "MAX_TOTAL_SUBGRAPHS", 1):
            with self.assertRaisesRegex(WorkflowInputError, "maximum of 1 subgraph"):
                self._load_document(document)

    def test_exact_size_limit_is_accepted(self):
        from nodemedic import parser
        payload = b'{"nodes":[],"links":[]}'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_bytes(payload)
            with patch.object(parser, "MAX_INPUT_BYTES", len(payload)):
                self.assertEqual(load_workflow(path).format, "saved_ui_workflow")

