import io
import urllib.request
import zipfile

from src.config import RAW_DIR

URL = "https://github.com/The-Atticus-Project/cuad/raw/main/data.zip"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL) as resp:
        data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(RAW_DIR)
    print("Extracted:", sorted(p.name for p in RAW_DIR.iterdir()))


if __name__ == "__main__":
    main()
