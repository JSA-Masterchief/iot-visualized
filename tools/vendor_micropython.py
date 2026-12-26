"""Fetch the official MicroPython RP2040 (Raspberry Pi Pico) firmware into site/mpy/ and check its sha256.

    python tools/vendor_micropython.py            # downloads the version pinned below if the file is missing or differs

The sim (site/assets/mpy.js) loads this UF2 and runs it on rp2040js. To move to a newer release: pick the file on
https://micropython.org/download/RPI_PICO/, change VERSION/DATE here, run the script, copy the printed sha256 into SHA256 and into
site/mpy/NOTICE.md, and re-run the browser checks (every example in site/mpy/examples/ must still run).
"""
import hashlib, sys, urllib.request
from pathlib import Path

VERSION, DATE = "v1.29.0", "20260824"
SHA256 = "e1160e602e277d85920adb5fe741435edccba9ba6ecadc85fdab75252eeff4e9"
NAME = f"RPI_PICO-{DATE}-{VERSION}.uf2"
URL = f"https://micropython.org/resources/firmware/{NAME}"
LICENSE_URL = f"https://raw.githubusercontent.com/micropython/micropython/{VERSION}/LICENSE"
OUT = Path(__file__).resolve().parent.parent / "site" / "mpy"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "iot-visualized-vendor"}), timeout=120) as r:
        return r.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / NAME
    if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != SHA256:
        data = get(URL)
        digest = hashlib.sha256(data).hexdigest()
        print(f"{NAME}: {len(data)} bytes, sha256 {digest}")
        if digest != SHA256:
            sys.exit("sha256 differs from the pinned value: check the release, then update SHA256 here and in site/mpy/NOTICE.md")
        f.write_bytes(data)
    (OUT / "LICENSE").write_bytes(get(LICENSE_URL))
    print("ok", f)


if __name__ == "__main__":
    main()
