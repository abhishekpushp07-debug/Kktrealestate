"""SPD1: split py-spy raw samples (record --idle) of one backend into where the time goes.
Main thread (event loop): idle (waiting in select) vs busy, busy split by area. Other threads: pymongo socket wait vs CPU.
usage: spd1_pyspy.py FILE_A FILE_B   (prints shares in % of each thread group, A vs B)"""

import collections
import sys

AREAS = [  # first match wins, checked from the innermost frame outwards
    ("gc / memory trim", ("_trim_memory", "gc.collect", "malloc_trim")),
    ("bson decode/encode", ("bson/", "_cbson", "decode_all", "_decode_all")),
    ("json / pydantic out", ("pydantic", "fastapi/encoders", "jsonable_encoder", "orjson", "json/encoder", "serialize_response",
                             "fastapi/routing.py:serialize")),
    ("motor / pymongo glue", ("motor/", "pymongo/")),
    ("auth / jwt / deps", ("deps.py", "jose/", "jwt", "passlib", "bcrypt")),
    ("booking detail handler", ("routers/bookings.py",)),
    ("grid handler", ("routers/blocks.py",)),
    ("other routers / services", ("routers/", "services/", "reports_v3/", "utils.py", "definitions", "rbac", "security/")),
    ("middleware / infra", ("infra.py", "starlette/middleware", "loadshed", "core/")),
    ("logging", ("logging/",)),
    ("asyncio / starlette / uvicorn", ("asyncio/", "starlette/", "uvicorn/", "h11", "httptools", "anyio/")),
]  # fmt: skip
IDLE = ("select (selectors.py", "epoll", "Runner.run (asyncio/runners.py", "run_forever (asyncio/base_events.py", "_run_once (asyncio/base_events.py")
WAIT = ("recv_into", "socket.py", "_receive_data", "receive_message", "wait (threading.py", "_wait_for_tstate_lock",
        "get (queue.py", "_worker (concurrent/futures/thread.py:81)", "sleep", "select (selectors", "Condition.wait")  # fmt: skip


def load(path):
    main, other = collections.Counter(), collections.Counter()
    for ln in open(path, errors="ignore"):
        stack, _, n = ln.rstrip().rpartition(" ")
        if not n.isdigit():
            continue
        n = int(n)
        frames = stack.split(";")
        leaf = frames[-1]
        if "Thread._bootstrap" not in frames[0]:  # the main thread runs the event loop
            if any(k in leaf for k in IDLE):
                main["idle (loop waiting)"] += n
                continue
            for name, keys in AREAS:
                if any(k in f for f in reversed(frames) for k in keys):
                    main[name] += n
                    break
            else:
                main["other"] += n
        else:
            if any(k in leaf for k in WAIT):
                other["threads waiting (socket / queue / sleep)"] += n
            elif any("bson" in f or "_cbson" in f for f in frames):
                other["threads CPU: bson"] += n
            else:
                other["threads CPU: other"] += n
    return main, other


def show(title, a, b):
    ta, tb = sum(a.values()) or 1, sum(b.values()) or 1
    print(f"\n{title}: samples A {ta} · B {tb}")
    busy_a, busy_b = ta - a.get("idle (loop waiting)", 0), tb - b.get("idle (loop waiting)", 0)
    for k in sorted(set(a) | set(b), key=lambda k: -(a.get(k, 0) + b.get(k, 0))):
        print(f"  {k:36s} {100 * a.get(k, 0) / ta:6.2f}% → {100 * b.get(k, 0) / tb:6.2f}%   "
              f"(of busy {100 * a.get(k, 0) / max(busy_a, 1):5.1f}% → {100 * b.get(k, 0) / max(busy_b, 1):5.1f}%)")


if __name__ == "__main__":
    ma, oa = load(sys.argv[1])
    mb, ob = load(sys.argv[2])
    show("event-loop thread", ma, mb)
    show("other threads", oa, ob)
