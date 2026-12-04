"""Fetch the original chronological CSV from the UCI Bank Marketing archive."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile


SOURCE_URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
CSV_MEMBER = "bank-additional/bank-additional-full.csv"
CSV_SHA256 = "74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8"
DEFAULT_DATA = Path("data/bank-additional-full.csv")


def verify_csv(payload: bytes) -> None:
    if sha256(payload).hexdigest() != CSV_SHA256:
        raise ValueError("CSV checksum mismatch. Use the original UCI bank-additional-full.csv.")


def download_data(destination: Path = DEFAULT_DATA, archive: Path | None = None) -> Path:
    if destination.is_file():
        verify_csv(destination.read_bytes())
        return destination

    if archive is None:
        with urlopen(SOURCE_URL, timeout=60) as response:
            source = response.read()
    else:
        source = archive.read_bytes()

    with ZipFile(BytesIO(source)) as outer:
        with ZipFile(BytesIO(outer.read("bank-additional.zip"))) as inner:
            payload = inner.read(CSV_MEMBER)
    verify_csv(payload)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(payload)
            temporary.close()
            temporary_path.replace(destination)
        finally:
            temporary_path.unlink(missing_ok=True)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--archive", type=Path, help="Extract a previously downloaded UCI archive.")
    args = parser.parse_args()
    print(download_data(args.output, args.archive))
