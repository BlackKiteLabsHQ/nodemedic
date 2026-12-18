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

    def test_output_cannot_overwrite_input_workflow(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workflow.json"
            original = '{"nodes":[],"links":[]}'
            path.write_text(original, encoding="utf-8")
            with self.assertRaises(SystemExit) as raised:
                main(["check", str(path), "--output", str(path)])
            self.assertEqual(raised.exception.code, 3)
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_output_cannot_alias_input_through_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "workflow.json"
            alias = Path(directory) / "alias.json"
            original = '{"nodes":[],"links":[]}'
            source.write_text(original, encoding="utf-8")
            alias.symlink_to(source)
            with self.assertRaises(SystemExit) as raised:
                main(["check", str(source), "--output", str(alias)])
            self.assertEqual(raised.exception.code, 3)
            self.assertEqual(source.read_text(encoding="utf-8"), original)

    def test_version_flag_exits_zero(self):
        with self.assertRaises(SystemExit) as raised:
            main(["--version"])
        self.assertEqual(raised.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
