# Ubuntu apt 等待缓存锁（unattended-upgrades）踩坑记录

对应环境：Windows 上的 Ubuntu 虚拟机，主机名 `haha-ubuntu-1`。这一篇接在 `VMware-VMnet8网段调整-5W1H.md` 后面，当时是在 Ubuntu 里执行 `sudo apt install net-tools`。

## Who：谁

- 小哈：在 Ubuntu 终端里安装 `net-tools`，遇到一直等待缓存锁，后来说明不需要自动更新，并确认问题已经解决。
- 蜜雪薇薇总队长：根据终端截图说明锁是谁占着的、怎么关掉自动更新，以及 `sudo` 等密码时为什么看起来没反应。

## What：发生了什么

2026-12-10 下午（北京时间），小哈在 Ubuntu 里执行：

```bash
sudo apt install net-tools
```

终端没有开始安装，而是反复刷同一句：

```text
正在等待缓存锁：无法获得锁 /var/lib/dpkg/lock-frontend。锁正由进程 10555（unattended-upgr）持有
```

截图里最后一行还写着已经等了 135 秒。这不是 `net-tools` 这个包装不上，是 Ubuntu 的自动更新 `unattended-upgrades`（进程 10555）正在占用软件包锁，`apt` 在排队等它放锁。

## When：什么时候

2026-12-10（北京时间）：

- 13:14：小哈发来终端截图。`sudo apt install net-tools` 一直在等缓存锁，锁由进程 10555（`unattended-upgr`）持有，已等待约 135 秒。
- 13:19：小哈说不需要自动更新，问怎么取消。
- 13:23：小哈又发来截图。自动更新仍占着锁，已等待约 86 秒。三条关闭命令被一起贴进终端，随后按了 `Ctrl+C`，小哈说输入没反应。
- 13:28：小哈说可以了。

## Where：在哪里

- Ubuntu 虚拟机终端，提示符是 `haha@haha-ubuntu-1:~$`。
- 被占用的锁文件：`/var/lib/dpkg/lock-frontend`。
- 占锁的进程：10555，名字显示为 `unattended-upgr`，也就是 `unattended-upgrades`。

## Why：为什么会卡住

`apt` 和系统自动更新共用 `/var/lib/dpkg/lock-frontend`。自动更新还没结束时，手动执行的 `apt` 拿不到这把锁，就会一直显示「正在等待缓存锁」。

不要删这个锁文件，也不要强杀这个进程。锁文件本身不是故障，删掉或强杀可能把正在进行的软件包操作打断。

如果只是想看虚拟机 IP，不必为此安装 `net-tools`，直接运行 `ip addr` 即可。

## How：怎么处理

### 1. 先确认是不是自动更新占着锁

看报错里的进程号和名字。这次是：

```text
锁正由进程 10555（unattended-upgr）持有
```

可以另开一个终端查看它还在不在：

```bash
ps -p 10555 -o pid,etime,cmd
```

进程已经结束的话，这边的安装会自己继续。

### 2. 不需要自动更新时，关掉它

在 Ubuntu 终端里一条一条运行，不要三条一起贴：

```bash
sudo systemctl stop unattended-upgrades
sudo systemctl disable unattended-upgrades
sudo systemctl disable --now apt-daily.timer apt-daily-upgrade.timer
```

再把自动更新的开关改成 0：

```bash
sudo nano /etc/apt/apt.conf.d/20auto-upgrades
```

把里面两行改成：

```text
APT::Periodic::Update-Package-Lists "0";
APT::Periodic::Unattended-Upgrade "0";
```

保存退出后，再运行：

```bash
sudo apt install net-tools
```

关掉自动更新后，系统不会再自己打安全补丁，需要时再手动执行 `sudo apt update` 和 `sudo apt upgrade`。

### 3. 这次又踩到的坑：sudo 等密码时，屏幕上什么都不显示

13:23 的截图里，三条命令是一起贴进去的：

```text
haha@haha-ubuntu-1:~$ sudo systemctl stop unattended-upgrades
sudo systemctl disable unattended-upgrades
sudo systemctl disable --now apt-daily.timer apt-daily-upgrade.timer
^C
haha@haha-ubuntu-1:~$ sudo systemctl stop unattended-upgrades
```

后面两行没有各自的提示符，说明它们没有被当成独立命令执行。第一个 `sudo` 在等密码时，后面贴进去的内容可能被当成密码吃掉。

`sudo` 输入密码时，屏幕上不会出现任何字符，连星号也没有，所以会以为键盘没反应。直接把密码输完，按回车。

如果卡住了，先按一次 `Ctrl+C` 回到提示符，再一条一条运行。每条等它跑完、重新出现 `haha@haha-ubuntu-1:~$`，再输入下一条。

## 结果

- 13:28，小哈说可以了。这次卡住的原因是自动更新占着 `apt` 的缓存锁，不是 `net-tools` 没有安装候选。
- 截图里没有留下「自动更新已经停掉」或「net-tools 已经装好」的命令输出，所以这两项的最终状态以小哈当时的确认为准，这里不另外写成已经验证过。
