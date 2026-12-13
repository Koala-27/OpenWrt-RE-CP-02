#!/bin/sh
# Run over SSH at the management address assigned by the upstream DHCP server.
set -eu
[ "$(cat /tmp/sysinfo/board_name)" = jdcloud,re-cp-02 ]
[ "$(uci get network.lan.proto)" = dhcp ]
[ "$(uci get network.lan.device)" = br-lan ]
for port in lan1 lan2 lan3 wan; do
    [ -d "/sys/class/net/br-lan/brif/$port" ] || { echo "Missing bridge port: $port"; exit 1; }
done
for service in dnsmasq odhcpd mihomo owjdxb; do
    if pidof "$service" >/dev/null; then
        echo "Unexpected service: $service"
        exit 1
    fi
done
[ -z "$(ls /sys/class/ieee80211/ 2>/dev/null)" ]
if grep -q '^/dev/mmcblk0p2 /overlay ' /proc/mounts; then
    echo 'Old SD overlay active'
    exit 1
fi
ip -4 addr show dev br-lan | grep 'inet '
echo 'Switch bridge and management address verified'
