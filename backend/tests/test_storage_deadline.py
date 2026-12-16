"""3I: a hung object-storage connection is retried inside the request budget (never held until the 60 s cut-off)."""

import socket
import threading
import time

import pytest
import requests

import storage


def test_small_put_hung_storage_retries_within_request_budget(monkeypatch):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(10)
    conns = []
    threading.Thread(target=lambda: [conns.append(s.accept()) for _ in range(5)], daemon=True).start()
    monkeypatch.setattr(storage, "STORAGE_URL", f"http://127.0.0.1:{s.getsockname()[1]}")
    monkeypatch.setattr(storage, "REQUEST_BUDGET_S", 30.0)
    monkeypatch.setitem(storage._state, "key", "k")
    t = time.monotonic()
    with pytest.raises(requests.Timeout):
        storage._put("a/b.pdf", b"%PDF-1.4\n%EOF", "application/pdf")
    took = time.monotonic() - t
    s.close()
    assert len(conns) == 3, conns
    assert took < 30.0 - 5, took


def test_small_put_connect_timeout_is_the_attempt_slot_not_5s(monkeypatch):
    """The gateway can take > 5 s to accept a connection after a large upload: connect gets the same slot as read."""
    seen = []

    def fake_put(url, headers, data, timeout):
        seen.append(timeout)
        raise requests.ConnectTimeout("slow accept")

    monkeypatch.setattr(storage.requests, "put", fake_put)
    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setitem(storage._state, "key", "k")
    with pytest.raises(requests.ConnectTimeout):
        storage._put("a/b.pdf", b"%PDF-1.4\n%EOF", "application/pdf")
    assert len(seen) == 3 and all(isinstance(t, float) for t in seen), seen  # one number = connect and read
    assert seen[0] >= (storage.REQUEST_BUDGET_S - 8) / 3 - 1, seen
