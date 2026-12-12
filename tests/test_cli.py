import tempfile
import unittest
from pathlib import Path

from nodemedic.cli import main


class CliTests(unittest.TestCase):
    def test_valid_workflow_returns_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text('{"nodes":[],"links":[]}', encoding="utf-8")
            self.assertEqual(main(["check", str(path)]), 0)

    def test_workflow_errors_return_one(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            path.write_text(
                '{"nodes":[{"id":1,"type":"A"}],"links":[[1,1,0,2,0,"IMAGE"]]}',
                encoding="utf-8",
            )
            self.assertEqual(main(["check", str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
