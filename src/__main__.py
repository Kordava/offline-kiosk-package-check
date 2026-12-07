"""Check that a kiosk ZIP contains every required regular file."""

import argparse
import json
from pathlib import Path
import stat
from zipfile import BadZipFile, ZipFile


def validate_path(name):
    """Reject ambiguous spellings of a relative archive member path."""
    if (not isinstance(name, str) or "\\" in name or "\0" in name
            or any(part in {"", ".", ".."} for part in name.split("/"))):
        raise ValueError(f"invalid member path: {name!r}")
    return name


def required_paths(manifest):
    """Read the manifest and reject duplicate or overlapping path declarations."""
    required, optional = manifest["required"], manifest.get("optional", [])
    if not isinstance(required, list) or not isinstance(optional, list):
        raise ValueError("required and optional paths must be lists")
    names = [validate_path(name) for name in required + optional]
    if len(set(names)) != len(names):
        raise ValueError("duplicate manifest path")
    return set(required)


def files(archive):
    """Read only the ZIP index and select unambiguous regular file entries."""
    seen, regular = set(), set()
    for entry in archive.infolist():
        name = validate_path(entry.orig_filename.removesuffix("/"))
        if name in seen:
            raise ValueError(f"duplicate ZIP path: {name}")
        seen.add(name)
        kind = stat.S_IFMT(entry.external_attr >> 16)
        if not entry.is_dir() and kind in (0, stat.S_IFREG):
            regular.add(name)
    return regular


def main():
    """Report each missing required path and return a failing exit status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        required = required_paths(json.loads(args.manifest.read_text(encoding="utf-8")))
        with ZipFile(args.archive) as archive:
            missing = sorted(required - files(archive))
    except (OSError, BadZipFile, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    for name in missing:
        print(f"missing {name}")
    if not missing:
        print("all required kiosk files present")
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
