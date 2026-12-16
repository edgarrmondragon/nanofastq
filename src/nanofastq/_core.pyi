# Copyright 2026 Edgar Ramírez-Mondragón

nanoarrow_version: str
"""Version number of the runtime nanoarrow library as a string."""

nanoarrow_version_info: tuple[int, int, int]
"""Version number of the runtime nanoarrow library as a tuple of integers."""

def open_stream(path: str, batch_size: int = 65536) -> object: ...
def open_file_stream(
    file: object,
    batch_size: int = 65536,
    offset: int | None = None,
) -> object: ...
