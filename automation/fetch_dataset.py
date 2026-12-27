import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DESTINATION = (
    ROOT / "data" / "raw"
    / "default_of_credit_card_clients.xls"
)

SOURCE_URL = (
    "https://archive.ics.uci.edu/static/public/350/"
    "default+of+credit+card+clients.zip"
)

ARCHIVE_MEMBER = "default of credit card clients.xls"

EXPECTED_SHA256 = (
    "30c6be3abd8dcfd3e6096c828bad8c2f"
    "011238620f5369220bd60cfc82700933"
)


def main():
    print("=== UCI DATASET ACQUISITION ===")
    print(f"Source: {SOURCE_URL}")

    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "CreditReportingPortfolio/1.0"}
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        archive_data = response.read()

    with zipfile.ZipFile(io.BytesIO(archive_data)) as archive:
        dataset = archive.read(ARCHIVE_MEMBER)

    checksum = hashlib.sha256(dataset).hexdigest()

    print(f"Downloaded bytes: {len(dataset):,}")
    print(f"SHA-256: {checksum}")

    if checksum != EXPECTED_SHA256:
        raise RuntimeError("Downloaded dataset checksum mismatch.")

    print("PASS: Remote source integrity verified.")

    DESTINATION.parent.mkdir(parents=True, exist_ok=True)

    if DESTINATION.exists():
        existing_checksum = hashlib.sha256(
            DESTINATION.read_bytes()
        ).hexdigest()

        if existing_checksum != EXPECTED_SHA256:
            raise RuntimeError("Existing local dataset mismatch.")

        print("PASS: Existing dataset matches official source.")
        print("INFO: Existing file preserved.")

    else:
        temporary_path = DESTINATION.with_suffix(".tmp")

        temporary_path.write_bytes(dataset)
        temporary_path.replace(DESTINATION)

        print(f"Dataset saved: {DESTINATION}")

    print("SUCCESS: Dataset acquisition completed.")


if __name__ == "__main__":
    main()
