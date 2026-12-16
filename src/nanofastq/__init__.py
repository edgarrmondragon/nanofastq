# Copyright 2026 Edgar Ramírez-Mondragón

"""Tiny FASTQ reader exposing the Arrow PyCapsule stream interface."""

from __future__ import annotations

from nanofastq._core import nanoarrow_version, nanoarrow_version_info
from nanofastq._reader import BinaryReadable, FastqReader, read_fastq

__all__ = [
    "BinaryReadable",
    "FastqReader",
    "nanoarrow_version",
    "nanoarrow_version_info",
    "read_fastq",
]
