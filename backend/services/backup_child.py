"""B4 Q-185: the CPU-heavy backup steps in a child process, so the app's request threads never wait on the GIL.
python -m services.backup_child dump <rid|->   → JSON {path, counts, db_counts, sha256, size} (same bytes as before)
python -m services.backup_child count <path>   → JSON frames per collection"""

import json
import sys

if __name__ == "__main__":
    import storage
    from services import backup_py

    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "dump":
        out = backup_py.dump(storage._db(), backup_py.progress_for(arg) if arg != "-" else None)
    else:
        out = backup_py.frame_counts(arg)
    print(json.dumps(out))
