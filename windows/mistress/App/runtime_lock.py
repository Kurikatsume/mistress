"""OS-owned lock; stale file is not a running process."""
from contextlib import contextmanager
import os
@contextmanager
def app_lock(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a+b") as f:
        f.seek(0,2)
        if not f.tell():f.write(b"0");f.flush()
        f.seek(0)
        if os.name=="nt":
            import msvcrt
            try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:raise RuntimeError("Mistress läuft bereits.")
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
