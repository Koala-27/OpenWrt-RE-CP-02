# OpenWrt 25.12.6 · JD-Cloud RE-CP-02

在 Actions 中手动运行 Build OpenWrt 25.12.6。工作流校验官方 ImageBuilder 散列、测试配方、构建并检查实际 SquashFS、设备元数据、镜像大小与软件清单，通过后上传 Artifact 并发布对应提交的 Release。推送本身不会启动构建。

| 配置时机 | 内容与理由 |
| --- | --- |
| 板级首次生成 | config_generate 只在 network 或 system 文件为空或缺失时生成对应文件。让其从 board.json 创建 DSA 端口、WAN、设备 MAC、兼容版本、LED 与系统默认项。本机只有 lan1–lan3 和独立 WAN。上游 ramips 通用默认值会额外声明 lan4，首启策略从 br-lan 剔除该条目。DHCP 基础配置来自 dnsmasq 和 odhcpd 软件包。 |
| SquashFS 固定文件 | fstab 供 preinit 在可写层建立前选择 Extroot。防火墙固定关闭 LAN→WAN 直转发及流量卸载，并把 wwan/wwan6 纳入 WAN 区。更换上游防火墙版本时需复审这份完整配置。 |
| 内置策略、首启写入 | 99-jdc-policy 在板级生成后设置 LAN 192.168.2.1/24、ULA、IPv6 /60、packet steering、DHCP 7 天、上海时区及 WWAN 双栈。IPv4 无线 metric 10、有线 30。保留板级端口、系统及 IPv6 服务的其余默认值。 |
| 开机后配置 | 通过有线 LAN 设置管理密码、公钥、Wi-Fi STA/SSID/密码、2.4 GHz AP，以及 Mihomo 订阅、DNS 接管、节点小宝、Samba、上游访问例外。恢复服务前 LAN 客户端的普通公网转发关闭。 |

## SD 与升级

p1 按标签 `swap` 启用，p2 按 UUID `58cda07b-e7ae-4046-8610-4f409f5f564e` 作为默认 ext4 Extroot（/overlay），p3 按 UUID `6e56e9a6-b8b4-4ec0-a627-9c2d1a5589a7` 挂到 /data。固件不会分区或格式化。实机检查时 p1 仍叫 zycswap，刷机前需把实际标签调整为 swap，或提供已经准备好的卡。外部应用的挂载检查和绝对路径也要从 /zyc 改到 /data。

干净部署使用已备份、空的 p2。已有 upper/work 或旧 Extroot 标记的卡可能覆盖新镜像配置或回退到内部闪存；后续升级也要单独备份检查 p2，LuCI 取消保留配置不会擦除 SD。p2 未就绪时可能使用内部 overlay，在确认挂载前不要向其安装 Samba 或恢复大文件。

构建前可运行 `python scripts/test_recipe.py`。刷前比对 Release 的 sha256sums，在路由器用 `sysupgrade -T /tmp/镜像.bin` 校验。刷后从仓库在支持输入重定向的终端运行 `ssh root@192.168.2.1 sh -s < scripts/check_device.sh`，核实实际挂载。只有实机冷启动能验证读卡时序与 Extroot 切换。

[上游 config_generate](https://github.com/openwrt/openwrt/blob/v25.12.6/package/base-files/files/bin/config_generate) · [官方镜像与 ImageBuilder](https://downloads.openwrt.org/releases/25.12.6/targets/ramips/mt7621/)
