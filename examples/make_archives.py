"""Generate two tiny kiosk ZIPs with different full paths."""

from zipfile import ZipFile


def create_zip(filename, page):
    """Write a synthetic display page and its theme at the supplied paths."""
    with ZipFile(filename, "w") as archive:
        archive.writestr(page, "<main>Welcome</main>")
        archive.writestr("screen/theme.css", "main { color: black; }")


if __name__ == "__main__":
    create_zip("complete.zip", "screen/index.html")
    create_zip("wrong-path.zip", "backup/index.html")
