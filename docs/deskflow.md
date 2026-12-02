# Deskflow 键鼠共享

在安装菜单中选择第 13 项，或运行 `./install.sh --apply --only deskflow`。`apps` 分组和推荐预设也包含 Deskflow。

## Debian 12

模块通过 APT 安装 Bookworm 的 `flatpak`，再以当前用户从 Flathub 安装稳定版 `org.deskflow.deskflow` 及其运行时。如系统已能运行 `deskflow`，或已安装用户级、系统级的 Deskflow Flatpak，脚本会沿用现有版本。首次安装所需的 KDE 运行时可能比应用本身大得多。[Deskflow 安装要求](https://github.com/deskflow/deskflow#operating-systems) · [Flathub 上的 Deskflow](https://flathub.org/apps/org.deskflow.deskflow)

**Debian 12 的 GNOME 43 用户要共享键鼠，请在登录界面选择「GNOME on Xorg」。** Deskflow 的 Wayland 键鼠共享依赖桌面提供输入接口，上游列出的 GNOME 起点为 46。安装 Flatpak 可以提供应用的 Qt 和程序库，桌面提供的接口版本取决于当前会话。[Deskflow 上游 Wayland 支持说明](https://github.com/deskflow/deskflow/discussions/7499)

## Arch

使用官方软件仓库的 `deskflow` 包，由 pacman 解析依赖。已有安装时沿用当前版本。[Arch 软件包](https://archlinux.org/packages/extra/x86_64/deskflow/)

## 使用

从应用列表打开 Deskflow，选择服务器或客户端，填入连接信息并完成配对。使用 Flatpak 时，也可以运行 `flatpak run org.deskflow.deskflow`。安装模块保留现有设置和证书，连接参数由使用者在应用中管理。
