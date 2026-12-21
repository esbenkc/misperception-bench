"""Load the frozen survey tables for historical tracks and source rebuilds."""
import atexit
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

# Pin the data tree itself so either archive or pre-cleanup history suffices.
TREE = "3c8338bf222ccd4a1ce1012331bb3e179d3579f7"
ROOT = Path(__file__).resolve().parent


def snapshot():
    bundle = ROOT / "survey-inputs.zip"
    if bundle.exists():  # Detached RunPod bundle without a Git checkout
        return bundle.read_bytes()
    command = ["git", "archive", "--format=zip", TREE, "pairs*.csv",
               "*/pairs*.csv", "*/items.yaml", "v3/question_references.csv"]
    try:
        return subprocess.check_output(command, cwd=ROOT)
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(
            "Historical tracks and rebuilding v4 require the archived survey tables. "
            "In a shallow clone run git fetch origin c644bb04792a4ed4a0cb74c6ef7b02e2aacca167."
        ) from exc


@lru_cache(maxsize=1)
def survey_inputs():
    """Extract inputs outside the new data/ directory for this process only."""
    tmp = tempfile.TemporaryDirectory(prefix="survey-inputs-")
    atexit.register(tmp.cleanup)
    with zipfile.ZipFile(BytesIO(snapshot())) as archive:
        archive.extractall(tmp.name)
    return Path(tmp.name)


if __name__ == "__main__":
    sys.stdout.buffer.write(snapshot())
