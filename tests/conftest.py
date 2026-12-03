"""Tests that read the private studio data (episodes, config) are skipped when it is not checked out
(public forks and pull requests); everything else runs on code alone."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HAS_DATA = (ROOT / "config" / "studio.yml").exists() and (ROOT / "episodes").exists()
NEEDS_DATA = {"test_all_episodes_and_ledgers_validate", "test_policy_blocks_spend_upload_and_minutes", "test_pause_file_blocks",
              "test_qa_gates_fail_on_wrong_resolution_and_missing_review"}


def pytest_collection_modifyitems(config, items):
    if HAS_DATA:
        return
    skip = pytest.mark.skip(reason="private studio data not checked out")
    for it in items:
        if it.name in NEEDS_DATA:
            it.add_marker(skip)
