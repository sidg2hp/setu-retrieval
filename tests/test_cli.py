import json
import subprocess
import sys


def test_cli_validates_real_dataset_and_exports_unconfirmed_review(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "setu.cli", "validate-data"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["documents"] == 160
    output = tmp_path / "review.csv"
    export = subprocess.run(
        [sys.executable, "-m", "setu.cli", "review-export", "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert export.returncode == 0, export.stderr
    assert output.exists()
    assert "human_confirmed" in output.read_text(encoding="utf-8-sig")
