"""Export the image as the GNU tar subset understood by the Android Linux bridge."""

import copy
import posixpath
import sys
import tarfile
from pathlib import Path, PurePosixPath


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Invalid image path: {name}")
    return path.as_posix()


def open_output(target):
    return tarfile.open(target, "w:xz", format=tarfile.GNU_FORMAT, preset=3)


def normalize(source, target):
    with tarfile.open(source) as image, open_output(target) as rootfs:
        entries = image.getmembers()
        links = {safe_name(item.name) for item in entries if item.issym()}
        for item in entries:
            name = safe_name(item.name)
            if name == "." or name.startswith(("dev/", "proc/", "sys/")):
                continue
            if any(parent.as_posix() in links for parent in PurePosixPath(name).parents):
                raise ValueError(f"Image entry descends through a symbolic link: {name}")
            item = copy.copy(item)
            item.name = name
            if item.isdir():
                rootfs.addfile(item)
            elif item.issym():
                if item.linkname.startswith("/"):
                    item.linkname = posixpath.relpath(item.linkname.lstrip("/"), posixpath.dirname(name) or ".")
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), item.linkname))
                safe_name(resolved)
                rootfs.addfile(item)
            elif item.isfile() or item.islnk():
                with image.extractfile(item) as content:
                    if item.islnk():
                        item.size = content.seek(0, 2)
                        content.seek(0)
                        item.type = tarfile.REGTYPE
                        item.linkname = ""
                    rootfs.addfile(item, content)


def package_directory(source, target):
    root = Path(source)

    def filter_entry(item):
        name = safe_name(item.name)
        if "__pycache__" in PurePosixPath(name).parts or name.startswith(("data/", "dev/", "proc/", "sys/", "tmp/")):
            return None
        if name in {"qemu-aarch64-static", "opt/automind/verify-arm64.py"}:
            return None
        if item.name.startswith("./"):
            item.name = name
        if item.issym() and item.linkname.startswith("/"):
            item.linkname = posixpath.relpath(item.linkname.lstrip("/"), posixpath.dirname(name) or ".")
        if item.issym():
            safe_name(posixpath.normpath(posixpath.join(posixpath.dirname(name), item.linkname)))
        if item.islnk():
            item.type = tarfile.REGTYPE
            item.linkname = ""
            item.size = (root / name).stat().st_size
        return item if item.isdir() or item.issym() or item.isfile() else None

    with open_output(target) as rootfs:
        for entry in sorted(root.iterdir()):
            rootfs.add(entry, arcname=entry.name, filter=filter_entry)


if __name__ == "__main__":
    source, target = sys.argv[1:]
    if Path(source).is_dir():
        package_directory(source, target)
    else:
        normalize(source, target)
