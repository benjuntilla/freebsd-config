#!/compat/linux/usr/bin/python3
"""Exit 0 if Linuxulator supports open(dir, O_TMPFILE | O_EXCL) and reopening the file through /proc/self/fd."""
import os, sys

before = set(os.listdir("/tmp"))
try:
    fd = os.open("/tmp", os.O_TMPFILE | os.O_EXCL | os.O_RDWR | os.O_CLOEXEC, 0o500)
except OSError as exc:
    print(f"O_TMPFILE unsupported: {exc}", file=sys.stderr)
    sys.exit(1)
os.write(fd, b"hello")
st = os.fstat(fd)
assert st.st_nlink == 0, f"file still has {st.st_nlink} links"
assert st.st_mode & 0o777 == 0o500, oct(st.st_mode)
assert not [n for n in set(os.listdir("/tmp")) - before if n.startswith(".tmpfile.")], "name left behind"
try:
    again = os.open(f"/proc/self/fd/{fd}", os.O_RDONLY)
except OSError as exc:
    print(f"/proc/self/fd is missing files (mount fdescfs on /dev/fd): {exc}", file=sys.stderr)
    sys.exit(2)
assert os.read(again, 10) == b"hello"
