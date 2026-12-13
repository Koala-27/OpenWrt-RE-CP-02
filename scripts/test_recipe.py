import pathlib
import shlex
import unittest

from verify import verify_metadata

ROOT = pathlib.Path(__file__).resolve().parents[1]


def volumes():
    sections = []
    for line in (ROOT / "files/etc/config/fstab").read_text().splitlines():
        fields = shlex.split(line, comments=True)
        if not fields:
            continue
        if fields[0] == "config":
            sections.append({"type": fields[1]})
        elif fields[0] == "option":
            sections[-1][fields[1]] = fields[2]
    return sections


class RecipeTests(unittest.TestCase):
    def test_dsa_metadata(self):
        metadata = {
            "compat_version": "1.1",
            "new_supported_devices": ["jdcloud,re-cp-02"],
            "supported_devices": ["jdcloud,re-cp-02 - Image version mismatch"],
            "version": {"version": "25.12.6", "target": "ramips/mt7621", "board": "jdcloud_re-cp-02"},
        }
        verify_metadata(metadata)
        metadata["new_supported_devices"] = ["other,board"]
        with self.assertRaises(SystemExit):
            verify_metadata(metadata)

    def test_storage(self):
        enabled = [v for v in volumes() if v.get("enabled") == "1"]
        self.assertCountEqual([(v["type"], v.get("target"), v.get("label"), v.get("uuid")) for v in enabled], [
            ("swap", None, "swap", None),
            ("mount", "/data", None, "6e56e9a6-b8b4-4ec0-a627-9c2d1a5589a7"),
        ])

    def test_board_generated_files(self):
        for name in ("system", "wireless", "dhcp", "firewall"):
            self.assertFalse((ROOT / "files/etc/config" / name).exists(), name)

    def test_baked_network_without_custom_boot_hooks(self):
        network = (ROOT / "files/etc/config/network").read_text()
        fields = [shlex.split(line) for line in network.splitlines() if line.strip()]
        self.assertCountEqual([row[2] for row in fields if row[:2] == ["list", "ports"]],
                              ["lan1", "lan2", "lan3", "wan"])
        self.assertEqual([row[2] for row in fields if row[:2] == ["config", "interface"]],
                         ["loopback", "lan"])
        lan = fields[fields.index(["config", "interface", "lan"]) + 1:]
        self.assertIn(["option", "device", "br-lan"], lan)
        self.assertIn(["option", "proto", "dhcp"], lan)
        self.assertFalse((ROOT / "files/etc/uci-defaults").exists())

    def test_packages(self):
        packages = (ROOT / "apk.txt").read_text().split()
        self.assertEqual(len(packages), len(set(packages)))
        self.assertEqual(packages, sorted(packages, key=lambda p: p.startswith("-")))
        for package in ("block-mount", "kmod-fs-ext4", "kmod-mmc-mtk", "-kmod-tun", "-dnsmasq",
                        "-odhcpd-ipv6only", "-firewall4", "-wpad-basic-mbedtls",
                        "-kmod-mt7915e", "dropbear", "-ppp", "-ppp-mod-pppoe"):
            self.assertIn(package, packages)
        self.assertFalse({p for p in packages if "-" + p in packages})


if __name__ == "__main__":
    unittest.main()
