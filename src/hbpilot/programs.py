"""Plain UTF-8 programs in the user's Documents folder."""
import os
from tempfile import NamedTemporaryFile


def program_path(folder, name):
    name = name.strip()
    if name.lower().endswith(".pilot"):
        name = name[:-6].strip()
    if not name or name.startswith(".") or any(c in name for c in "/\\:\0"):
        raise ValueError("Enter a program name without a folder or leading dot.")
    path = folder / (name + ".pilot")
    if path.is_symlink():
        raise ValueError("Choose a regular file.")
    return path


def save_source(path, source):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        try:
            temp.write(source.encode("utf-8"))
            temp.close()
            os.replace(temp.name, path)
        finally:
            if os.path.exists(temp.name):
                os.unlink(temp.name)
