"""Checks for command chronology and device files retained by focal readers."""
from datetime import datetime
import io
from pathlib import Path
import tarfile


def timestamp(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError('Evidence timestamp requires a time zone')
    return instant


def collected_files(stream, directory, read_bytes=Path.read_bytes):
    """Require an exact, regular-file copy of the recorded tar stream."""
    directory = Path(directory)
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError('Missing regular device directory')
    actual = {}
    for path in directory.rglob('*'):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError('Non-regular device entry')
        if path.is_file():
            actual[path.relative_to(directory)] = path
    members = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(read_bytes(stream))) as archive:
            for member in archive:
                name = Path(member.name.removeprefix('./'))
                if name.is_absolute() or '..' in name.parts:
                    raise ValueError('Unsafe collected path')
                if member.isdir():
                    continue
                if not member.isfile() or name in members:
                    raise ValueError('Unexpected or duplicate collected entry')
                members[name] = archive.extractfile(member).read()
    except tarfile.TarError as exc:
        raise ValueError('Unreadable collected stream') from exc
    if not members or set(members) != set(actual):
        raise ValueError('Collected member set differs from device files')
    if any(read_bytes(actual[name]) != data for name, data in members.items()):
        raise ValueError('Collected bytes differ from device files')
    return len(members)
