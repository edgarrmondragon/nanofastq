# Copyright 2026 Edgar Ramírez-Mondragón

"""Test the distribution metadata."""

import json
import re
from importlib.metadata import distribution

from nanofastq import nanoarrow_version, nanoarrow_version_info


def test_nanoarrow_version() -> None:
    """Test the version of nanoarrow statically linked by us."""
    matched = re.fullmatch(r"\d+\.\d+\.\d+", nanoarrow_version)
    assert matched is not None, (
        "we should not ship a wheel built against a nanoarrow snapshot or prerelease"
    )

    assert len(nanoarrow_version_info) == 3
    assert all(part >= 0 for part in nanoarrow_version_info)


def test_sbom_lists_compiled_in_components() -> None:
    """Test the SBOM shipped in the wheel's metadata (PEP 770)."""
    files = [f for f in distribution("nanofastq").files or [] if "sboms" in f.parts]
    assert len(files) == 1

    sbom = json.loads(files[0].read_text(encoding="utf-8"))
    assert sbom["bomFormat"] == "CycloneDX"

    names = {c["name"] for c in sbom["components"]}
    assert {"nanoarrow", "nanobind"} <= names
    assert all(c["version"] for c in sbom["components"])

    nanoarrow = next(c for c in sbom["components"] if c["name"] == "nanoarrow")
    assert nanoarrow["version"] == nanoarrow_version
