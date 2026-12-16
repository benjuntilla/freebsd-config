#!/compat/linux/usr/bin/python3
"""Exit 0 if Linuxulator epoll_ctl accepts EPOLLOUT on inotify (FreeBSD PR 300076)."""
import ctypes, os, select, sys

libc = ctypes.CDLL("libc.so.6", use_errno=True)
ifd = libc.inotify_init1(0x80800)  # IN_NONBLOCK | IN_CLOEXEC
if ifd < 0:
    sys.exit(f"inotify_init1 failed: errno={ctypes.get_errno()}")
ep = select.epoll()
try:
    ep.register(ifd, select.EPOLLIN | select.EPOLLOUT | select.EPOLLRDHUP | select.EPOLLET)
except OSError as exc:
    print(f"FreeBSD PR 300076 present: {exc}", file=sys.stderr)
    sys.exit(1)
finally:
    ep.close()
    os.close(ifd)
