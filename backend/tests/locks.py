"""Named cross-worker locks for tests that rewrite the same shared demo record (xdist workers share one backend)."""

import contextlib
import fcntl
import os


@contextlib.contextmanager
def shared_record(name: str):
    with open(os.path.join(os.path.dirname(__file__), f".record-{name}.lock"), "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
