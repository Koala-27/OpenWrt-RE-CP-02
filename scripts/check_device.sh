#!/bin/sh
# Read-only post-flash acceptance test. Run via: ssh root@192.168.2.1 sh -s < scripts/check_device.sh
set -eu
[ "$(cat /tmp/sysinfo/board_name)" = jdcloud,re-cp-02 ]
awk '$1=="/dev/mmcblk0p2" && $2=="/overlay" && $3=="ext4"{ok=1} END{exit !ok}' /proc/mounts || { echo 'Extroot inactive'; exit 1; }
awk '$1=="/dev/mmcblk0p3" && $2=="/data" && $3=="ext4"{ok=1} END{exit !ok}' /proc/mounts || { echo 'Data mount missing'; exit 1; }
grep -q '^/dev/mmcblk0p1[[:space:]]' /proc/swaps || { echo 'SD swap inactive'; exit 1; }
[ "$(uci get network.lan.ipaddr)" = 192.168.2.1/24 ]
[ "$(uci get dhcp.lan.leasetime)" = 7d ]
echo 'Extroot, data, swap and LAN defaults verified'
