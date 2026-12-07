# Offline Kiosk Package Check

A kiosk technician checks a synthetic ZIP before loading it onto an offline display. An optional help page can be omitted. A file named `index.html` in the wrong directory leaves `screen/index.html` missing.

[Run and verify the demo](#run-and-verify-the-demo).

## Run and verify the demo

Use CPython 3.12.x and a POSIX shell with `mktemp` and `diff`. Verified on Linux with CPython 3.12.3. In a Bash shell, start in the repository root.
The zipapp is installed as an executable in a temporary directory, and the
demo calls it from that directory.

```bash
set -euo pipefail
project=$(pwd)
demo_dir=$(mktemp -d)
trap 'rm -rf -- "$demo_dir"' EXIT
tool="$demo_dir/offline-kiosk-package-check"
python3.12 -B -m zipapp src -p '/usr/bin/env python3.12' -o "$tool"
cd "$demo_dir"
python3.12 -B "$project/examples/make_archives.py"
"$tool" "$project/examples/manifest.json" complete.zip
if "$tool" "$project/examples/manifest.json" wrong-path.zip > missing.txt; then exit 1; else test "$?" -eq 1; fi
grep -Fx 'missing screen/index.html' missing.txt
cd "$project"
python3.12 -B -m unittest discover -s tests -v
```

The complete archive passes without the optional help page. The second archive reports the exact missing path `screen/index.html`.

## Why every archive path is compared in full

A basename comparison would accept `backup/index.html` for a file the kiosk opens at `screen/index.html`. The [checker](src/__main__.py) compares regular file paths without extracting members and rejects ambiguous names. The [CLI tests](tests/test_cli.py) cover missing files, duplicate ZIP paths, and an entry that is a directory.
