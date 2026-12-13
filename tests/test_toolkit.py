import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from shift_devops.cli import main
from shift_devops.cost import summarize
from shift_devops.security import scan

class ToolkitTests(unittest.TestCase):
    def test_cost(self):
        report = summarize("examples/costs.csv")
        self.assertEqual(report["total"], "350")
        self.assertEqual(report["services"][0]["service"], "EC2")
    def test_mixed_currency(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"cost.csv"
            p.write_text("provider,service,cost,currency\naws,S3,10,USD\nazure,VM,1,INR\n")
            with self.assertRaises(ValueError):
                summarize(p)
    def test_scan_redacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = "AK" + "IA" + "A"*16
            (Path(tmp)/"example.txt").write_text(key)
            result = scan(tmp)
            self.assertEqual(result["findings"][0]["rule"], "aws-key-id")
            self.assertNotIn(key, json.dumps(result))
    def test_dry_run_never_executes(self):
        with tempfile.TemporaryDirectory() as tmp, patch("shift_devops.cli.subprocess.run") as run, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["deploy", "aws", tmp, "--bucket", "example"]), 0)
            run.assert_not_called()
            self.assertEqual(main(["deploy", "azure", tmp, "--account", "example", "--container", "artifacts"]), 0)
            run.assert_not_called()
    def test_pipeline_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            dest = Path(tmp)/"ci.yml"
            self.assertEqual(main(["pipeline", "--output", str(dest)]), 0)
            self.assertIn("Python CI", dest.read_text())
            self.assertEqual(main(["pipeline", "--output", str(dest)]), 2)
    def test_execute_calls_cli(self):
        with tempfile.TemporaryDirectory() as tmp, patch("shift_devops.cli.subprocess.run") as run, contextlib.redirect_stdout(io.StringIO()):
            run.return_value.returncode = 0
            self.assertEqual(main(["deploy", "aws", tmp, "--bucket", "example", "--execute"]), 0)
            self.assertEqual(run.call_args.args[0][:3], ["aws", "s3", "sync"])

if __name__ == "__main__":
    unittest.main()
