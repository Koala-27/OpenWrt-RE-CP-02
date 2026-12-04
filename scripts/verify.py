#!/usr/bin/env python3
"""Check the actual sysupgrade SquashFS, not just the staging directory."""
import pathlib
import subprocess
import sys

dist, files, packages = map(pathlib.Path, sys.argv[1:])
images = list(dist.glob("*jdcloud_re-cp-02*squashfs-sysupgrade.bin"))
assert len(images) == 1, f"Expected one sysupgrade image: {images}"
image = images[0]
# Device firmware partition: 0xf70000 bytes (DTS).
# ImageBuilder performs its own image size checks; metadata may follow payload.
assert image.stat().st_size <= 16000 * 1024 + 65536, "Image exceeds profile limit plus metadata"
data = image.read_bytes()
expected = {f"etc/config/{name}": (files / "etc/config" / name).read_bytes()
            for name in ("network", "firewall", "dhcp", "fstab", "system")}
expected["data/.keep"] = (files / "data/.keep").read_bytes()
offset = -1
while True:
    offset = data.find(b"hsqs", offset + 1)
    if offset < 0:
        sys.exit("No SquashFS containing all expected files found")
    # Validate magic candidates using the real filesystem reader.
    for path, content in expected.items():
        result = subprocess.run(
            ["unsquashfs", "-o", str(offset), "-cat", str(image), path],
            capture_output=True,
        )
        if result.returncode or result.stdout != content:
            break
    else:
        print(f"Verified all {len(expected)} embedded files at SquashFS offset {offset}")
        break

manifests = list(dist.glob("*.manifest"))
assert len(manifests) == 1, f"Expected one package manifest: {manifests}"
installed = {line.split()[0] for line in manifests[0].read_text().splitlines() if line.strip()}
requested = packages.read_text().split()
# ABI-suffixed library names are resolved by ImageBuilder; check exact
# exclusions and explicitly requested non-library packages.
missing = [p for p in requested if not p.startswith(("-", "lib")) and p not in installed]
unexpected = [p[1:] for p in requested if p.startswith("-") and p[1:] in installed]
assert not missing and not unexpected, f"Missing: {missing}; unexpected: {unexpected}"
print(f"Verified package manifest; {image.name}: {image.stat().st_size} bytes")
