# OpenWrt-RE-CP-02

JD-Cloud RE-CP-02 专用固件。基于官方 OpenWrt 25.12.6 ImageBuilder（ramips/mt7621，PROFILE=jdcloud_re-cp-02），不编译内核，不使用第三方软件源。仅通过 Actions → Build OpenWrt 25.12.6 → Run workflow 手动构建；push、PR、定时任务均不触发。构建及验证成功后自动发布 GitHub Release，同时保留该次运行的 Artifacts（14 天）。Release 标签为 `v25.12.6-build.<run_number>.<run_attempt>`，指向实际构建提交，每次运行或重试独立发布，不覆盖历史固件。

## 文件

- apk.txt：原始软件包清单，含负号排除项。
- files/etc/config/{network,firewall,dhcp,fstab}：将原 1.0.5C uci-defaults 脚本的静态配置直接写入 SquashFS。
- files/etc/config/system：直接内置中国上海时区，保留官方系统默认值与设备兼容版本。
- files/data/.keep：保证固件存在 /data 挂载点。
- scripts/verify.py：从实际 sysupgrade.bin 中读取 SquashFS，逐字节核对内置配置并核查软件包清单。
- .github/workflows/build.yml：固定官方版本及 ImageBuilder SHA256，手动构建、验证、上传 Artifacts 及发布 Release。

## 默认配置

- 系统时区：Asia/Shanghai（CST-8，UTC+08:00），保留官方 NTP 服务器及 RE-CP-02 的 compat_version=1.1。
- LAN: 192.168.2.1/24，IPv6 分配 /60，ULA fd93:767d:f493::/48，packet steering=1。
- WAN DHCP / DHCPv6；wwan DHCP metric=10，wan metric=30，wwan6 引用 @wwan。
- 禁用 LAN→WAN forwarding，关闭软件/硬件 flow offloading；WAN zone 增加 wwan/wwan6，保留官方其他规则。未配置代理前 LAN 客户端不会获得常规 WAN 转发，这是原脚本的行为。
- DHCP 起始 100，数量 150，租期 7d；保留 dnsmasq 默认及 odhcpd 首启生成的双栈参数。
- SD swap 使用 label zycswap；数据卷使用指定 UUID，EXT4 挂载 /data（独立应用、配置、缓存及持久化数据目录），rw,noatime,nodev,nosuid；禁用匿名挂载和 swap，启用已配置项自动挂载。
- 不启用 Extroot，不格式化或修改 SD 卡分区，不使用预留 p2；静态 fstab 使官方 10-fstab 不再执行 block detect。原脚本可保留运行时探测到的其他条目，本固件无法预知这些条目，也不会自动创建；需要时手动添加。
- 依据 RE-CP-02 实际硬件及 DTS，仅将 lan1、lan2、lan3 加入 br-lan，保留独立 wan。不内置 MAC 地址、DUID 实际值、Wi-Fi 密码、SSH 私钥；官方设备检测及随机 DUID 生成仍保留，后者会修改 Overlay。Wi-Fi STA 连接需自行配置。
- 不内置原自定义首次启动脚本，不禁用官方通用初始化脚本。运行时仍可能有正常的 Overlay 修改。

## 验证与刷机

旧版使用 `/zyc` 的外部应用脚本（例如 Mihomo 启动脚本）需同步更新为 `/data`；数据卷 UUID 不变，无需重新格式化或迁移 SD 卡内文件。

仅适用于已运行兼容 OpenWrt 的 JD-Cloud RE-CP-02；官方提供 sysupgrade.bin 而非通用 factory.bin。刷机前备份配置和 SD 数据；如需使用固件内置默认配置，不保留旧配置（旧 Overlay 或 Extroot 可能遮盖新配置）。不要绕过设备或镜像校验。

启动后检查：

    cat /tmp/sysinfo/board_name
    for f in network firewall dhcp fstab system; do cat "/rom/etc/config/$f"; done
    uci show network
    uci show firewall
    uci show dhcp
    uci show fstab
    uci show system
    date
    df -h
    block info
    cat /proc/swaps

## 上游依据

- https://downloads.openwrt.org/releases/25.12.6/targets/ramips/mt7621/
- https://github.com/openwrt/openwrt/blob/v25.12.6/target/linux/ramips/mt7621/base-files/etc/board.d/02_network
- https://github.com/openwrt/openwrt/blob/v25.12.6/target/linux/ramips/dts/mt7621_jdcloud_re-cp-02.dts
- https://github.com/openwrt/openwrt/blob/v25.12.6/package/base-files/files/bin/config_generate
- https://github.com/openwrt/firewall4/blob/b6e5157527d361f99ad52eaa6da273cb0f2dfd59/root/etc/config/firewall
- https://github.com/openwrt/openwrt/blob/v25.12.6/package/network/services/dnsmasq/files/dhcp.conf
- https://github.com/openwrt/openwrt/blob/v25.12.6/package/network/services/odhcpd/files/odhcpd.defaults

首次提交未运行构建，也未进行实机验证。
