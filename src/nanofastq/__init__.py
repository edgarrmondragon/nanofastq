# Copyright 2026 Edgar Ramírez-Mondragón

"""Tiny FASTQ reader exposing the Arrow PyCapsule stream interface."""

from __future__ import annotations

from nanofastq._core import nanoarrow_version
from nanofastq._reader import BinaryReadable, FastqReader, read_fastq

__all__ = ["BinaryReadable", "FastqReader", "nanoarrow_version", "read_fastq"]
