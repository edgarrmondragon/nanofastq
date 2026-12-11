# Free-threaded Python

nanofastq supports free-threaded CPython 3.14t and 3.15t. The extension declares that it does not
need the GIL, so importing it keeps the GIL off.

## How it works

- `CMakeLists.txt` passes `FREE_THREADED` to `nanobind_add_module`. On a free-threaded
  interpreter this makes the module declare `Py_MOD_GIL_NOT_USED`. Without it, importing
  `nanofastq._core` turns the GIL back on and emits a `RuntimeWarning`. On GIL builds the flag does
  nothing, and the abi3 wheel is unchanged.
- The C parser (`src/fastq.c`) keeps all of its state per stream and has no mutable globals, so
  streams on different threads share nothing.
- File objects are the one shared resource. A stream over a seekable file object seeks to its own
  position before every read, so several streams can share one file object. With the GIL, that
  seek and the read after it ran as one step, as long as neither released the GIL. Without the
  GIL, another thread can seek in between and the stream gets the wrong data. `src/module.cc`
  therefore holds `seek_mutex`, an `nb::ft_mutex`, around the seek and the read:
  - It is one lock for all file objects. Those streams are limited by Python file I/O anyway, and
    streams over paths never take it.
  - On GIL builds `nb::ft_mutex` does nothing, so nothing changes there.
  - The lock is taken after attaching to the interpreter. PyMutex detaches while it waits, so it
    cannot deadlock against a thread that holds the lock and is waiting to attach again.

Before the lock, scanning one `BytesIO` from 8 threads at once returned wrong data in about half of
the runs on 3.14t. It never failed on the GIL build.

## Wheels

Free-threaded interpreters cannot load abi3 wheels, so cibuildwheel builds one wheel per Python
(`cp314t-*`, `cp315t-*`) alongside the single `cp312-abi3` wheel.

- **No `abi3t` wheel.** Python 3.15 adds `abi3t`, a stable ABI for free-threaded builds (PEP 803),
  and nanobind 3.1 can build it, but only in its "split mode". Split mode needs a separate nanobind
  package installed at runtime, and nanofastq has no runtime dependencies. Revisit this if nanobind
  can ever build `abi3t` without that package.
- **No 3.13t wheel.** Free threading was experimental in 3.13. Adding `cp313t-*` to the
  cibuildwheel build list is enough to build one.
- polars and duckdb have no free-threaded wheels (they would build from source), so the
  free-threaded wheel tests install only `pytest` and `pyarrow`, and the tests that need polars or
  duckdb skip.

The package has the `Programming Language :: Python :: Free Threading :: 2 - Beta` classifier.
Move it to `3 - Stable` once free-threaded support has proven itself in real use.

## Testing

- `test_concurrent_scans_of_one_file_object` (`tests/test_file_objects.py`) has 8 threads scan one
  seekable file object at once, plain and gzipped.
- `test_does_not_enable_the_gil` (`tests/test_reader.py`) checks that the GIL is still off after
  the import. It runs only on free-threaded builds. pytest's `filterwarnings = error` also fails
  the run if the import warns about turning the GIL on.
- The `test-free-threaded` job in `.github/workflows/ci.yml` builds from the sdist on 3.14t and
  3.15t, on Linux, macOS and Windows.

To run them locally:

```sh
uv venv -p 3.14t .venv-ft
VIRTUAL_ENV=.venv-ft uv pip install . pytest pyarrow
.venv-ft/bin/python -m pytest
```

## Rules for changes

- Any state that Python calls in `module.cc` share needs a lock (`nb::ft_mutex`), even if it was
  safe under the GIL.
- Keep the parser free of mutable globals.
