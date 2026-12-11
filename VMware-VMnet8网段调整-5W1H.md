# VMware VMnet8 网段调整记录（5W1H）

对应课程文档：`C:\Users\ha\Desktop\ai学习笔记\尚硅谷大模型技术之VMware.docx` 中的「配置网络」和「虚拟机网络IP修改地址配置」。小哈把这一段称为 2.3.2。

## Who：谁

- 小哈：提出按文档修改虚拟机网络，并要求把改法截图标出来，方便后面写文档。
- 蜜雪薇薇总队长：在 Windows 主机上改 VMware 的配置文件、注册表和主机虚拟网卡，并做了标注截图。

## What：做了什么

把 VMware 的 NAT 虚拟网络 VMnet8，从 `192.168.177.0/24` 改成文档里的 `192.168.10.0/24`。

对齐后的地址：

| 位置 | 目标 |
| --- | --- |
| VMnet8 子网 | `192.168.10.0` |
| NAT 网关 | `192.168.10.2` |
| 主机虚拟网卡 VMnet8 | `192.168.10.1` |
| Ubuntu 网卡 ens33 | `192.168.10.150`（原本就是这个地址，没有改） |

## When：什么时候

2026-12-09（北京时间）：

- 16:53：NAT、DHCP 配置文件改成 `192.168.10`。
- 18:02：管理员确认后，注册表里的主机地址改成 `192.168.10.1`，并重启 VMware NAT Service 和 VMnetDHCP。
- 18:07：再次管理员确认后，把主机网卡「VMware Network Adapter VMnet8」设为静态地址 `192.168.10.1`。
- 18:08：从主机 `192.168.10.1` ping Ubuntu `192.168.10.150`，3 次都通。
- 18:19：Ubuntu 里安装 `ssh` / `openssh-server` 报「没有可安装候选」。
- 18:36：确认是 `apt update` 解析不了域名，本地索引没有 `openssh-server`。
- 18:40：`resolvectl status` 显示 `ens33` 没有 DNS；Ubuntu ping 网关 `192.168.10.2` 是通的。
- 18:49：临时执行 `sudo resolvectl dns ens33 192.168.10.2` 后，`sudo apt install -y ssh` 可以下载。
- 18:59：小哈在 Ubuntu 有线连接的 IPv4 里把 DNS 设好，`resolvectl status` 仍显示 `192.168.10.2`。

## Where：在哪里

- Windows 物理机上的 VMware Workstation。
- Ubuntu 虚拟机：`D:\软件\ubuntu\Ubuntu 64 位.vmx`，主机名 `haha-ubuntu-1`。
- NAT 配置：`C:\ProgramData\VMware\vmnetnat.conf`
- DHCP 配置：`C:\ProgramData\VMware\vmnetdhcp.conf`
- 注册表：`HKLM\SYSTEM\CurrentControlSet\Services\VMnetDHCP\Parameters\VirtualEthernetSegments\8` 的 `HostIpAddress`
- 主机网卡：`VMware Network Adapter VMnet8`

## Why：为什么要这么做

课程文档写明：在自定义网络配置之前，虚拟机已经可以通过宿主机连接外网。这一步不是为了让虚拟机能上网。

原因是虚拟机分到的内网虚拟 IP 会动态变化，而 Windows 上的 Xshell 要靠这个 IP 连接虚拟机，地址一变就不方便。所以要把虚拟机的内网虚拟 IP 固定下来。

这次动手之前，Ubuntu 已经是静态地址 `192.168.10.150/24`，但 VMware 的 VMnet8 还在 `192.168.177.0/24`。两边不在同一个网段，主机访问不到这台 Ubuntu。所以要把 VMware 这一侧也改成 `192.168.10.0`。

## How：怎么改的

文档里的做法是打开「编辑 → 虚拟网络编辑器」，选 VMnet8，把子网改成 `192.168.10.0`，再在 NAT 设置里把网关改成 `192.168.10.2`。

这台电脑上的虚拟网络编辑器列表是空的，管理员打开后也是空的。日志写着 `Unable to get subnet address of vmnet8`。所以没有在编辑器界面里改，而是直接改了配置文件、注册表和主机网卡。

![虚拟网络编辑器列表为空，右下角更改设置是管理员入口](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-1-step-editor-admin.png)

### 1. 改 NAT 配置文件

文件：`C:\ProgramData\VMware\vmnetnat.conf`

`ip = 192.168.177.2` 改为 `ip = 192.168.10.2`

![NAT 配置改前改后](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-3-step-nat-conf.png)

### 2. 改 DHCP 配置文件

文件：`C:\ProgramData\VMware\vmnetdhcp.conf`

- `subnet 192.168.177.0` 改为 `subnet 192.168.10.0`
- 地址池改为 `192.168.10.128` 到 `192.168.10.254`
- 路由和 DNS 改为 `192.168.10.2`
- 主机虚拟网卡固定地址 `fixed-address` 改为 `192.168.10.1`

![DHCP 配置改前改后](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-2-step-dhcp-conf.png)

### 3. 管理员确认后改注册表，并重启服务

18:02，管理员脚本把注册表 `HostIpAddress` 从 `0x01B1A8C0`（`192.168.177.1`）改成 `0x010AA8C0`（`192.168.10.1`），然后重启了 VMnetDHCP 和 VMware NAT Service。

NAT 服务启动日志写明：

```text
Using configuration file: C:\ProgramData\VMware\vmnetnat.conf.
IP address: 192.168.10.2
Subnet: 255.255.255.0
Device: vmnet8.
```

这时配置和注册表已经是 `192.168.10`，但主机网卡仍拿着 16:30 通过 DHCP 领到的旧地址 `192.168.177.1`。续租时报「unable to contact your DHCP server」。

### 4. 再一次管理员确认，把主机网卡设成静态地址

18:07，用管理员权限执行：

```powershell
netsh interface ip set address name="VMware Network Adapter VMnet8" static 192.168.10.1 255.255.255.0
```

改完后，主机 VMnet8 为 `192.168.10.1/24`，来源是 Manual（静态），不再是 DHCP。

![这次实际改动的五步](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-4-step-how-changed.png)

![改前改后对照](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-5-step-after-admin.png)

### 5. 验证

```text
ping -S 192.168.10.1 192.168.10.150
```

3 次都有回复，TTL=64。ARP 里 `192.168.10.150` 对应 `00-0c-29-29-e9-92`，是这台 Ubuntu 的 ens33。

加 `-S 192.168.10.1` 是为了指定从主机 VMnet8 发出。不指定来源时，Windows 会把 `192.168.10.x` 交给 Clash Mi，回复 TTL=128，那不是虚拟机。

![从主机 ping Ubuntu 成功](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-6-step-ping-guest.png)

管理员打开的虚拟网络编辑器，列表仍然是空的：

![管理员打开的编辑器列表仍为空](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-vmnet8-20261209183128-7-step-editor-empty-admin.png)

## 结果

- 主机 VMnet8 与 Ubuntu `192.168.10.150` 已经在同一个网段，互相能 ping 通。
- NAT 网关 `192.168.10.2` 从主机 ping 时不回复。NAT 服务日志已经写明它加载的是 `192.168.10.2`。后来在 Ubuntu 里 `ping -c 2 192.168.10.2` 两次都通，所以主机 ping 不通这个网关，不能说明网关没起来。
- 后面装 SSH 失败，不是网段没对齐，是 Ubuntu 的 `ens33` 没有 DNS。DNS 补上之后，`sudo apt install -y ssh` 可以下载，安装过程在设置 `openssh-server`。详见下一节。

## 这次踩的坑：装 SSH 报「没有可安装候选」，原因是 Ubuntu 没有 DNS

### 现象

2026-12-09 18:19（北京时间），小哈在 Ubuntu 终端执行 `sudo apt install -y ssh` 和 `sudo apt install -y openssh-server`，两条都报「没有可安装候选」。

当时容易误判成软件包名不对，或者软件源坏了。`ssh` 在较新的 Ubuntu 里确实常常只是一个会带上 `openssh-server` 的包，但这次两个名字都没有候选，根因不在包名。

### 排查

18:36，三条输出对上了。

`sudo apt update` 解析不了软件源域名：

```text
错误:2 http://cn.archive.ubuntu.com/ubuntu jammy InRelease
  暂时不能解析域名“cn.archive.ubuntu.com”
错误:1 http://security.ubuntu.com/ubuntu jammy-security InRelease
  暂时不能解析域名“security.ubuntu.com”
W: 部分索引文件下载失败。如果忽略它们，将转而使用旧的索引文件。
```

`apt-cache policy openssh-server` 显示本地没有这个包：

```text
openssh-server:
  已安装：（无）
  候选：（无）
  版本列表：
```

`ip route` 说明路由本身是有的：

```text
default via 192.168.10.2 dev ens33 proto static metric 20100
169.254.0.0/16 dev ens33 scope link metric 1000
192.168.10.0/24 dev ens33 proto kernel scope link src 192.168.10.150 metric 100
```

接着看 DNS。`resolvectl status` 里 `Link 2 (ens33)` 是 `Current Scopes: none`，没有 DNS Servers。同一张图里 `ping -c 2 192.168.10.2` 两次都有回复，没有丢包。所以虚拟机能找到网关，只是不知道向谁查域名。`apt update` 因此下不了索引，本地索引里没有 `openssh-server`，安装就报没有可安装候选。

排查时的终端截图（安装报没有可安装候选、`apt update` 解析失败、`apt-cache policy`、`ip route`、DNS 为空时的 `resolvectl`）没有留下原文件，这里改用当时的输出原文。能放进文档的图，是课程文档里 Ubuntu 有线设置的四张标注图，以及设置完成后的 `resolvectl status`。

### 先临时加上 DNS

在 Ubuntu 终端执行：

```bash
sudo resolvectl dns ens33 192.168.10.2
resolvectl status
```

加上之后，`ens33` 的 `Current Scopes` 变成 `DNS`，并出现：

```text
Current DNS Server: 192.168.10.2
       DNS Servers: 192.168.10.2
```

小哈随后确认：`sudo apt install -y ssh` 可以下载。安装输出里正在设置 `openssh-sftp-server`、`openssh-server` 和 `ssh`，并生成了 SSH 主机密钥。

`sudo resolvectl dns` 只改当前运行状态，重启后可能会丢。

### 长期生效：在 Ubuntu 的有线 IPv4 里写 DNS

要长期保存，不要去 Windows 上的 VMware「虚拟网络编辑器」。小哈打开过那个窗口，列表是空的。它管的是 VMware 的虚拟网络，不是 Ubuntu 里面的 DNS。

正确位置是 Ubuntu 桌面里的「有线设置」，课程文档「虚拟机网络IP修改地址配置」的标注如下。

1. 点 Ubuntu 右上角的网络图标，再点「有线已连接」下面的「有线设置」。

![Ubuntu 右上角打开有线设置](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-dns-20261209190345-1-ubuntu-wired-menu.png)

2. 先关闭有线网络，再点旁边的齿轮打开配置。

![先关闭有线网络，再打开齿轮](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-dns-20261209190345-2-ubuntu-wired-gear.png)

3. 切到「IPv4」，方式选「手动」。地址 `192.168.10.150`，子网掩码 `255.255.255.0`，网关 `192.168.10.2`。把 DNS 右侧的「自动」关掉，填入 `192.168.10.2`，点「应用」。

![IPv4 手动，DNS 关闭自动并填写 192.168.10.2](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-dns-20261209190345-3-ubuntu-ipv4-dns.png)

4. 应用后，把有线网络重新打开。

![应用后重新打开网络](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-dns-20261209190345-4-ubuntu-wired-reopen.png)

### 设置后的确认

18:59，小哈说已经设置好了，并再次执行 `resolvectl status`。`ens33` 仍然是：

```text
Current Scopes: DNS
     Protocols: +DefaultRoute +LLMNR -mDNS -DNSOverTLS DNSSEC=no/unsupported
Current DNS Server: 192.168.10.2
       DNS Servers: 192.168.10.2
```

![设置完成后 resolvectl status 显示 ens33 的 DNS 是 192.168.10.2](https://gitee.com/hanosong/picgo_drawingbed/raw/master/vmware-dns-20261209190345-5-resolvectl-dns-ok.png)

这次没有重启 Ubuntu 再查一遍，所以「重启后 DNS 还在」没有单独验证。按课程文档，写进有线连接 IPv4 的 DNS 是保存在连接配置里的。
