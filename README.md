# RE-CP-02 纯交换机固件

在 GitHub Actions 手动选择 pure-switch 分支构建。使用不保留配置升级。仅接一条上联，优先用光猫普通 LAN 口连接 LAN3，本机与 oesp 接 LAN1、LAN2。WAN 也加入同一网桥，可用作上联，跨 WAN 的流量需要 CPU 软件桥接。四个端口属于同一可信局域网。

上游光猫分配终端和交换机管理地址。刷机后在光猫租约表查看 OpenWrt 的新地址，使用有线连接登录 LuCI 或 SSH，设置 root 密码。原管理地址 192.168.2.1 不再固定。设备上电时应已有可用的上游 DHCP 服务。

镜像移除了本地 DHCP/DNS 服务、RA 服务、防火墙和无线驱动。保留 SD 卡数据分区和 swap 的原挂载规则，取消旧 Extroot 自动挂载，原卡分区内容保留。可通过 SSH 运行 scripts/check_device.sh 检查网桥和服务。
