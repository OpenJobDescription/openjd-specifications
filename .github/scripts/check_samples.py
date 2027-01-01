# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
"""Run `openjd check` on every sample template under samples/v2023-09/.

A sample that lists an extension no implementation supports yet is skipped, as the conformance
runner skips that extension's tests. The list of such extensions is read from the conformance
runner, conformance-tests/run_openjd_cli_tests.py, so there is one list to update when an
extension is released.

Every sample is checked, and the script exits 1 if any check fails.
"""

import ast
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
RUNNER = REPO / "conformance-tests" / "run_openjd_cli_tests.py"
SAMPLES = REPO / "samples" / "v2023-09"


def unreleased_extensions() -> list[str]:
    tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
    for node in tree.body:
        target = getattr(node, "target", None)
        if isinstance(node, ast.AnnAssign) and isinstance(target, ast.Name) and target.id == "UNRELEASED_EXTENSIONS":
            return list(ast.literal_eval(node.value))
    sys.exit(f"UNRELEASED_EXTENSIONS not found in {RUNNER}")


def main() -> int:
    unreleased = set(unreleased_extensions())
    failed: list[str] = []
    checked = skipped = 0
    for path in sorted(SAMPLES.rglob("*.yaml")):
        rel = path.relative_to(REPO)
        with path.open(encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        extensions = (doc.get("extensions") or []) if isinstance(doc, dict) else []
        pending = sorted(unreleased.intersection(extensions))
        if pending:
            print(f"Skipping: {rel} (uses unreleased {', '.join(pending)})")
            skipped += 1
            continue
        print(f"Checking: {rel}", flush=True)
        checked += 1
        if subprocess.run(["openjd", "check", str(path)]).returncode != 0:
            print(f"ERROR: {rel} failed checks")
            failed.append(str(rel))
    print(f"\n{checked} checked, {skipped} skipped, {len(failed)} failed")
    for rel in failed:
        print(f"  failed: {rel}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
