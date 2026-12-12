import tempfile
import unittest
from pathlib import Path

from nodemedic.engine import analyze_workflow
from nodemedic.parser import load_workflow


class EngineTests(unittest.TestCase):
    def analyze(self, payload):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(payload, encoding="utf-8")
            return analyze_workflow(load_workflow(path))

    def test_duplicate_node_ids_are_reported(self):
        findings = self.analyze(
            '{"nodes":[{"id":1,"type":"A"},{"id":1,"type":"B"}],"links":[]}'
        )
        self.assertIn("NM201", {item.code for item in findings})

    def test_missing_link_endpoint_is_reported(self):
        findings = self.analyze(
            '{"nodes":[{"id":1,"type":"A"}],"links":[[7,1,0,2,0,"IMAGE"]]}'
        )
        self.assertIn("NM302", {item.code for item in findings})

    def test_malformed_link_is_reported(self):
        findings = self.analyze('{"nodes":[],"links":[[1,2]]}')
        self.assertIn("NM301", {item.code for item in findings})


if __name__ == "__main__":
    unittest.main()
