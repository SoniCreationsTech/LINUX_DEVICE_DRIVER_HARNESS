"""Typed, read-only gateway. This is not a sandbox for an AI client's other tools."""
import hashlib
import json
import os
import stat
from pathlib import Path

MAX_FILE = 2 * 1024 * 1024
MAX_QUERY = 256
ALLOWED_SUFFIX = {'.c', '.h', '.rst', '.md', '.yaml', '.dts', '.dtsi'}
DENIED = {'private', 'secrets', 'credentials', 'knowledge', 'artifacts', 'logs', 'reports', 'build'}


def read_source(root: Path, relative: str) -> bytes:
    """Open each component without following symlinks, relative to a trusted root.

    Root and its ancestors must be controlled by the operator. Linux/POSIX only.
    Explicit root selection is not classification or exfiltration protection.
    """
    if not isinstance(relative, str) or len(relative) > 1024 or '\x00' in relative:
        raise PermissionError('invalid path')
    p = Path(relative)
    if p.is_absolute() or not p.parts or any(x in ('.', '..') or x.startswith('.') or x.lower() in DENIED for x in p.parts):
        raise PermissionError('path denied')
    if p.suffix not in ALLOWED_SUFFIX and p.name not in {'Kconfig', 'Makefile'} and not p.name.startswith('Kconfig.'):
        raise PermissionError('file type denied')
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open(root, flags | os.O_DIRECTORY)
    try:
        for part in p.parts[:-1]:
            nxt = os.open(part, flags | os.O_DIRECTORY, dir_fd=fd)
            os.close(fd)
            fd = nxt
        leaf = os.open(p.name, flags | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(leaf, 'rb') as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_FILE:
                raise PermissionError('file denied')
            data = handle.read(MAX_FILE + 1)
            if len(data) > MAX_FILE:
                raise PermissionError('file too large')
            return data
    finally:
        os.close(fd)


class Gateway:
    """Only search and identity are exposed. No arbitrary commands or write operations."""
    def __init__(self, index):
        self.index = index

    def call(self, operation: str, args: dict):
        if type(args) is not dict:
            raise PermissionError('invalid arguments')
        if operation == 'identity' and not args:
            return self.index.identity()
        if operation == 'search' and set(args) <= {'query', 'limit'} and 'query' in args:
            return self.index.query(args['query'], args.get('limit', 5))
        raise PermissionError('operation denied')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(data: bytes):
    return hashlib.sha256(data).hexdigest()
