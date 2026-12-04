#!/usr/bin/env python3
"""Validate one ImageBuilder output before release."""
import json
import pathlib
import subprocess
import sys
import tempfile


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def one(directory, pattern):
    matches = list(directory.glob(pattern))
    require(len(matches) == 1, f"Expected one {pattern}, got {matches}")
    return matches[0]


def verify_metadata(info):
    devices = info.get("new_supported_devices", info.get("supported_devices", []))
    require("jdcloud,re-cp-02" in devices, "Wrong supported device")
    require(info.get("compat_version") == "1.1", "Unexpected DSA compatibility version")
    version = info["version"]
    require((version["version"], version["target"], version["board"]) ==
            ("25.12.6", "ramips/mt7621", "jdcloud_re-cp-02"), "Wrong build profile")


def main(dist, files, packages, fwtool):
    image = one(dist, "*jdcloud_re-cp-02-squashfs-sysupgrade.bin")
    require(0 < image.stat().st_size <= 0xf70000, "Outside physical firmware partition limit")
    with tempfile.TemporaryDirectory() as temp:
        metadata = pathlib.Path(temp) / "metadata.json"
        subprocess.run([fwtool, "-i", metadata, image], check=True)
        info = json.loads(metadata.read_bytes())
        verify_metadata(info)

    expected = {p.relative_to(files).as_posix(): p.read_bytes()
                for p in files.rglob("*") if p.is_file()}
    data = image.read_bytes()
    offset = data.find(b"hsqs")
    while offset >= 0:
        base = ["unsquashfs", "-o", str(offset)]
        for path, content in expected.items():
            result = subprocess.run(base + ["-cat", image, path], capture_output=True)
            if result.returncode or result.stdout != content:
                break
        else:
            listing = subprocess.check_output(base + ["-ll", image], text=True)
            for module in ("mmc", "mmc-mtk", "30-fs-ext4"):
                require(f"/etc/modules-boot.d/{module} -> ../modules.d/{module}" in listing,
                        f"Missing preinit module link for {module}")
            break
        offset = data.find(b"hsqs", offset + 1)
    require(offset >= 0, "Embedded files differ or SquashFS missing")

    manifest = one(dist, "*.manifest")
    installed = {line.split()[0] for line in manifest.read_text().splitlines() if line.strip()}
    aliases = {"libgcc": "libgcc1", "libustream-mbedtls": "libustream-mbedtls20201210"}
    for token in packages.read_text().split():
        if token.startswith("-"):
            require(token[1:] not in installed, f"Unexpected {token[1:]}")
        else:
            require(token in installed or aliases.get(token) in installed, f"Missing {token}")
    print(f"Verified {image.name}, {image.stat().st_size} bytes, {len(installed)} packages")


if __name__ == "__main__":
    main(*(pathlib.Path(arg).resolve() for arg in sys.argv[1:]))
