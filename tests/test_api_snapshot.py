# SPDX-License-Identifier: GPL-3.0-or-later
"""The committed API snapshot is pinned by hash, so it can never drift silently."""

import hashlib
from datetime import date
from pathlib import Path

import pytest

from zadrya_data.snapshot import load_snapshot

SNAPSHOT_DIR = Path(__file__).parents[1] / "sources" / "api"

# The snapshot of the PsychonautWiki API and wiki fetched on 2026-11-17. See NOTICE
# and DATA_LICENSES.md.
SNAPSHOT_SHA256 = {
    "graphql.json": "d3a4823953c813f48f85c45ad4e6e16817d674798f9fb8c066aaf520f80dc64e",
    "mediawiki.json": "f8ff8b76b191daec12544517a1f038784653ced5d2d0e13ad9cdb09e728ae915",
    "snapshot.json": "4512dda3df3e85334692e2b1079d65ef7de3d0b35b558195b6912017fdfcee23",
}


@pytest.mark.parametrize("name", sorted(SNAPSHOT_SHA256))
def test_committed_snapshot_file_is_byte_for_byte_the_fetched_file(name: str) -> None:
    digest = hashlib.sha256((SNAPSHOT_DIR / name).read_bytes()).hexdigest()
    assert digest == SNAPSHOT_SHA256[name]


def test_committed_snapshot_loads() -> None:
    snapshot = load_snapshot(SNAPSHOT_DIR)
    assert snapshot.fetched_on == date(2026, 11, 17)
