#!/compat/linux/usr/bin/python3
"""Exit 0 if Linuxulator epoll_pwait preserves the caller's signal mask (FreeBSD PR 298878)."""
import ctypes, select, signal, sys


class EpollEvent(ctypes.Structure):
    _pack_ = 1
    _fields_ = [("events", ctypes.c_uint32), ("data", ctypes.c_uint64)]


libc = ctypes.CDLL("libc.so.6", use_errno=True)
signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR1})
before = signal.pthread_sigmask(signal.SIG_BLOCK, set())

ep = select.epoll()
try:
    ev = EpollEvent()
    sigset = (ctypes.c_uint64 * 16)(0)
    rc = libc.epoll_pwait(ep.fileno(), ctypes.byref(ev), 1, 0, ctypes.byref(sigset))
    if rc < 0:
        sys.exit(f"epoll_pwait failed: errno={ctypes.get_errno()}")
    after = signal.pthread_sigmask(signal.SIG_BLOCK, set())
    if before != after:
        print(
            f"FreeBSD PR 298878 present: sigmask changed from {before} to {after}",
            file=sys.stderr,
        )
        sys.exit(1)
finally:
    ep.close()
