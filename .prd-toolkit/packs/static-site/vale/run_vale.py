# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the pinned Vale on the given pages with the vale.ini beside this file. Exits with Vale's own code."""
import hashlib, io, os, platform, subprocess, sys, tarfile, tempfile, urllib.request
from pathlib import Path

VERSION = "3.33.2"
ASSETS = {  # (system, machine): (asset suffix, SHA-256 from vale_3.33.2_checksums.txt)
    ("Darwin", "arm64"): ("macOS_arm64", "a233d15282f7853ec3ffe6803ba6343e9c1278446e899a755cc4b01fe44b017e"),
    ("Darwin", "x86_64"): ("macOS_64-bit", "a04a27ebb579c58e6d33e283ad56a85bd01d695c2e1d5b8aa0c2b1594505ecb5"),
    ("Linux", "x86_64"): ("Linux_64-bit", "ef04b950da574cc8eda6bc51293e49efae84026a6a8df7928a7f8ca0333af706"),
    ("Linux", "aarch64"): ("Linux_arm64", "d2f15f127f6d495267775ca8ae86911adedff5f55792d53711470132ed933e69"),
}

def vale() -> Path:
    key = (platform.system(), platform.machine())
    if key not in ASSETS:
        sys.exit(f"run_vale: no pinned Vale for {key[0]} {key[1]}")
    suffix, want = ASSETS[key]
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "static-site-vale" / want
    exe = cache / "vale"
    if exe.is_file():
        return exe
    url = f"https://github.com/vale-cli/vale/releases/download/v{VERSION}/vale_{VERSION}_{suffix}.tar.gz"
    data = urllib.request.urlopen(url, timeout=60).read()
    got = hashlib.sha256(data).hexdigest()
    if got != want:
        sys.exit(f"run_vale: checksum mismatch for {url}: got {got}, want {want}")
    cache.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        body = t.extractfile("vale").read()
    fd, tmp = tempfile.mkstemp(dir=cache)
    with os.fdopen(fd, "wb") as f:
        f.write(body)
    os.chmod(tmp, 0o755)
    os.replace(tmp, exe)
    return exe

if len(sys.argv) < 2:
    sys.exit("usage: run_vale.py <page.html> ...")
ini = Path(__file__).resolve().parent / "vale.ini"
sys.exit(subprocess.run([str(vale()), "--no-global", "--config", str(ini), *sys.argv[1:]]).returncode)
