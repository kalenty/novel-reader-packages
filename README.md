# <img src="assets/youce.webp" width="36" alt=""> 游册 · Youce

[English](README.en.md) · [书库 API](#书库-api) · [所有版本](https://github.com/kalenty/novel-reader-packages/releases) · [Termux 安装与更新](#termux-一键安装与更新) · [国内下载（CNB）](https://cnb.cool/7abb8ef3/youce-packages)

把 TXT 和 EPUB 放进自己的书架，在浏览器里阅读。可以选中漏识别的标题补建章节，在全书和本章之间切换进度，也可以隐藏 EPUB 插图。书库保存在运行游册的设备上。

<p align="center"><img src="assets/library.png" width="24%" alt="书架 · Library"> <img src="assets/reading.png" width="24%" alt="正文 · Reading"> <img src="assets/progress.png" width="24%" alt="进度 · Progress"> <img src="assets/layout.png" width="24%" alt="排版 · Layout"></p>

## 桌面下载

<!-- downloads:start -->

**[0.19.0-rc10 · 预览版](https://github.com/kalenty/novel-reader-packages/releases/tag/testing-0.19.0-rc10-a685baf94e07)**

| 平台 | 下载 | 启动方式 |
| --- | --- | --- |
| Windows x64 | [youce-windows-amd64.zip](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc10-a685baf94e07/youce-windows-amd64.zip) | `Youce.cmd` |
| Linux x64 | [youce-linux-amd64.tar.gz](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc10-a685baf94e07/youce-linux-amd64.tar.gz) | `./youce` |
| Linux ARM64 | [youce-linux-arm64.tar.gz](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc10-a685baf94e07/youce-linux-arm64.tar.gz) | `./youce` |

[SHA256SUMS](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc10-a685baf94e07/SHA256SUMS) · [SHA256SUMS.asc](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc10-a685baf94e07/SHA256SUMS.asc)

<!-- downloads:end -->

### Windows x64

1. 下载 ZIP，右键选择 **全部解压**。保留解压后的所有文件。
2. 双击 **`Youce.cmd`**，保持命令窗口打开。
3. 在浏览器打开 [本机书架](http://127.0.0.1:8080/)，首次使用时创建管理员账号。

书库位于 `%LOCALAPPDATA%\Youce\data`。预览包没有 Windows Authenticode 签名，请在运行前核对下载来源和文件校验值。

**Windows x64 · Scoop**

```powershell
scoop bucket add youce https://github.com/kalenty/novel-reader-packages
scoop install youce/youce
youce
```

安装后用 `youce` 启动。更新前先停止服务、备份书库，然后运行 `scoop update youce`。Scoop 与 ZIP 版使用同一个书库，请勿同时运行。

### Linux x64 / ARM64

在空目录中执行以下命令。ARM64 设备将文件名中的 `amd64` 换成 `arm64`。

```sh
tar -xzf youce-linux-amd64.tar.gz
./youce
```

打开 [本机书架](http://127.0.0.1:8080/)。书库默认位于 `~/.local/share/youce`，设置过 `XDG_DATA_HOME` 时位于 `$XDG_DATA_HOME/youce`。构建与启动测试使用 Ubuntu 24.04，其他发行版需确认 glibc 兼容性。

### 更新与回退

从 0.19.0-rc5 起，便携版的本机管理员可在 **设置 → 版本与更新日志 → 安装更新** 下载并验证新版。下次手动运行原启动脚本时生效。使用 Scoop 安装时，请用 Scoop 更新。

在命令窗口按 **Ctrl+C** 停止服务，备份完整书库目录并保留旧版。将新版解压到新目录，继续用上述启动脚本打开原书库。直接运行底层程序可能使用不同的数据目录。回退时先停服，再恢复与旧版配套的备份。

<details>
<summary>校验桌面下载</summary>

从同一版本下载 `SHA256SUMS` 和 `SHA256SUMS.asc`。使用 [OpenPGP 公钥](https://kalenty.github.io/novel-reader-packages/novel-reader.gpg) 核对主指纹 `4A5257DA36C1DD201DD5725A7D02DF8EE817027D`，再验证清单签名。

```sh
gpg --show-keys --fingerprint novel-reader.gpg
gpg --import novel-reader.gpg
gpg --verify SHA256SUMS.asc SHA256SUMS
```

Windows 在 PowerShell 中运行 `Get-FileHash .\youce-windows-amd64.zip -Algorithm SHA256`，与清单中的同名文件逐位核对。Linux 在下载目录运行 `sha256sum --ignore-missing -c SHA256SUMS`。验证失败时请勿运行。

</details>

## Termux 一键安装与更新

**已有 0.19.0-rc5 或更高版本**，用本机管理员账号进入 **设置 → 版本与更新日志 → 更新并重启**。请先完成导入或编辑，保持 Termux 在运行。游册会先下载并校验，再停止服务、备份书库、安装并重启。服务恢复后刷新页面。若更新中断，可运行 `novel-reader status` 并查看 `~/.local/share/novel-reader-installer/update.log`。

**首次安装或从 rc4 及更早版本升级**，使用下面的命令。

适用于标准 Termux 的 Android ARM64。在 Termux 执行这一条命令即可：

```sh
(command -v curl >/dev/null || pkg install -y curl) && curl -fsSL https://raw.githubusercontent.com/kalenty/novel-reader-packages/bdaebda381cc96b083d5e9453f5dba9ba9e5df1f/install.sh | bash
```

脚本自动验证软件源公钥、配置独立软件源、安装并启动阅读器。完成后可[打开阅读器](http://127.0.0.1:8080/)。以后也可重新执行同一命令检查更新。

升级时先下载软件包，再停止服务并备份数据；安装器自己的备份默认保留最近两份，位于 `~/.local/share/novel-reader-installer/`。安装失败不会自动覆盖数据库，日志也保存在此目录。不改动 Termux 的其他软件源。

当前默认 **testing** 通道；已配置的通道会保留，不强制降级。远程脚本固定在可审查的提交，软件包仍由 APT 验签。完整安装升级与回滚尚待 Android 真机验收。

<details>
<summary>手动配置、更新与排错</summary>

## Termux 安装与更新（独立软件源）

适用于标准 Termux 的 Android ARM64（`dpkg --print-architecture` 应显示 `aarch64`）。**手动安装过 `.deb` 不会自动添加软件源**；首次使用 `pkg` 更新时，需要完成下面的一次性配置。它与 Termux 国内镜像独立，不需要等待国内镜像同步。

当前使用 **testing** 通道。真机升级和回滚仍待验收；现有版本高于候选版时不要强制降级。

### 1. 安装配置工具

```sh
pkg install curl gnupg
```

### 2. 验证公钥并添加软件源（只需一次）

主公钥指纹为 `4A5257DA36C1DD201DD5725A7D02DF8EE817027D`。下面的命令会自动核对完整指纹及证书数量，验证成功才保存公钥、添加软件源；不会执行下载的脚本，也不会关闭签名验证。

```sh
(
  set -eu
  : "${PREFIX:?请在 Termux 中执行}"
  mkdir -p "$PREFIX/etc/apt/keyrings" "$PREFIX/etc/apt/sources.list.d" "$PREFIX/etc/apt/preferences.d"
  reader_key=$(mktemp "$PREFIX/etc/apt/keyrings/novel-reader.XXXXXX")
  trap 'rm -f "$reader_key"' EXIT
  curl --fail --location --proto '=https' --proto-redir '=https' \
    https://kalenty.github.io/novel-reader-packages/novel-reader.asc -o "$reader_key"
  reader_key_info=$(gpg --batch --show-keys --with-colons "$reader_key" 2>/dev/null)
  reader_fingerprint=$(printf '%s\n' "$reader_key_info" | awk -F: '$1=="fpr" {print $10; exit}')
  reader_certificates=$(printf '%s\n' "$reader_key_info" | awk -F: '$1=="pub" {n++} END {print n+0}')
  if [ "$reader_fingerprint" != '4A5257DA36C1DD201DD5725A7D02DF8EE817027D' ] || [ "$reader_certificates" != 1 ]; then
    echo '公钥验证失败，未添加软件源。' >&2
    exit 1
  fi
  mv "$reader_key" "$PREFIX/etc/apt/keyrings/novel-reader.asc"
  printf 'deb [arch=aarch64 signed-by=%s/etc/apt/keyrings/novel-reader.asc] https://kalenty.github.io/novel-reader-packages testing main\n' "$PREFIX" \
    > "$PREFIX/etc/apt/sources.list.d/novel-reader.list"
  cat > "$PREFIX/etc/apt/preferences.d/novel-reader" <<'PINS'
Package: novel-reader
Pin: origin "kalenty.github.io"
Pin-Priority: 500

Package: *
Pin: origin "kalenty.github.io"
Pin-Priority: -1
PINS
  echo 'Novel Reader testing 软件源已配置。'
)
```

`signed-by` 将信任限定到这个软件源；优先级配置仅允许它提供 `novel-reader`，避免替换 Termux 的其他软件包。不要使用 `trusted=yes` 或 `--allow-unauthenticated`。

### 3. 首次安装

```sh
pkg update
apt-cache policy novel-reader
pkg install novel-reader
novel-reader version
novel-reader start
```

浏览器打开[本地阅读器](http://127.0.0.1:8080/)。首次运行创建管理员账号，没有预设密码。

### 以后更新已有安装

先停止服务，备份**完整数据目录**并保留旧安装包；默认目录为 `$HOME/.local/share/novel-reader`，设置过 `NOVEL_READER_DATA` 时以自定义目录为准。不要仅复制仍在运行的 SQLite 主文件。

```sh
novel-reader stop
# 在此备份完整数据目录，确认完成后再继续。
pkg update
apt-cache policy novel-reader
pkg install novel-reader
novel-reader version
novel-reader start
```

软件包更新不会自动重启正在运行的服务。

### 提示 already the newest version 时

```sh
dpkg-query -W -f='${Version}\n' novel-reader
apt-cache policy novel-reader
cat "$PREFIX/etc/apt/sources.list.d/novel-reader.list"
pkg update
```

- `policy` 应列出 `https://kalenty.github.io/novel-reader-packages` 和候选版本；未出现时检查源文件及 `pkg update` 的错误。
- 已安装版本等于或高于候选版时，不会升级；例如正式版 `0.18.5` 高于 `0.18.5~rc1`。
- 包版本已更新而网页仍显示旧版本时，确认旧服务已经停止并重新启动。
- 手工装过相同版本号的旧包时，APT 不按文件内容自动重装；先核对版本和 SHA256，不要盲目降级。
- GitHub Pages 无法访问、证书或签名验证失败时，更新可能保留旧索引。保留错误输出排查网络或密钥，不要关闭 TLS/签名验证，也不要期望更换 Termux 默认镜像会同步这个独立源。

</details>

<!-- library-api:start -->
## 书库 API

在「设置 → 书库访问令牌」为每个 Agent 创建独立令牌，默认只读，限当前账号。令牌只显示一次，可在设置中撤销。用密钥管理工具注入 `YOUCE_TOKEN`，不要写进 URL、代码或日志。跨设备请使用 HTTPS。

下面的 Bash 示例查询本机书库。请求头为 `Authorization: Bearer <token>`，无需 Cookie。

```bash
youce_api() {
  printf 'Authorization: Bearer %s\n' "${YOUCE_TOKEN:?请配置令牌}" |
    curl -fsS -H @- "http://127.0.0.1:8080/api/$1" "${@:2}"
}
youce_api 'books?page=1'
youce_api books -G --data-urlencode 'tag=旅行'
```

| 操作 | 接口（相对 `/api/`） | 参数或返回值 |
| --- | --- | --- |
| 查找 | `GET books` | `q` 搜索，`field` 可选 `title`、`author`、`tag`。返回 `books`、`total`、`page`，从第 1 页起，每页 24 本 |
| 详情 | `GET books/{id}` | 返回书名、作者、标签名数组 `tags`、版本 `version` 等 |
| 正文 | `GET books/{id}/chapters`、`GET books/{id}/chapter/{chapterId}` | 先取目录，再按章节 ID 读取段落 |
| 导入 | `POST books` | multipart 字段 `file`，一本 TXT 或 EPUB，最大 50 MiB。用返回的 `job` 查询 `GET jobs?id={job}`，结果数组中 `status=done` 时 `book` 为书籍 ID |
| 修改 | `PATCH books/{id}` | JSON，例如 `{"title":"示例书名","author":"示例作者"}`。省略 `tags` 保留原标签 |
| 改正文 | `POST books/{id}/edit` | JSON，例如 `{"op":"save-paragraph","version":1,"chapter":"章节ID","paragraph":"段落ID","text":"示例正文"}`，请使用刚读取的版本和 ID |
| 删除 | `DELETE books/{id}` | 删除整本书，执行前核对 ID 和书名 |

导入与修改需开启「允许导入与编辑」。删除整书需单独开启「允许删除书籍」。

**单本书的标签** · 用 `tag` 精确筛选，可重复传入，默认全部匹配，`match=any` 匹配任一。修改时先读详情，在本地添加、改名或移除目标名称，再用 PATCH 提交**完整数组**，例如 `{"tags":["旅行","随笔"]}`。传 `{"tags":[]}` 清空该书标签。避免并发修改，写完重新读取核对。

**账号标签库（rc10 起）** · 新旧令牌均可查询。增删改需单独授予「管理个人标签」，旧令牌不会自动获得写权限。单书标签仍需「允许导入与编辑」。rc9 访问该接口返回 403。

| 方法 | 接口 | 请求或结果 |
| --- | --- | --- |
| GET | `/api/tags` | 返回 `[{"id":"示例ID","name":"旅行"}]` |
| POST | `/api/tags` | `{"name":"旅行"}`，成功后重新查询取得 ID |
| PUT | `/api/tags` | `{"id":"示例ID","name":"游记"}`，同步更新关联书籍上的标签名 |
| DELETE | `/api/tags` | `{"id":"示例ID"}`，从关联书籍移除该标签，保留书籍 |

错误响应包含 `error`。`401` 请检查令牌，`403` 检查权限和 HTTPS，`404` 核对账号与 ID，`409` 请重新读取并核对冲突。
<!-- library-api:end -->

## 关于发布

本仓库公开分发安装包和发布工具，应用源码保留在私有仓库。testing 为预览通道。每个版本附带第三方许可，软件源的签名元数据有效期为 90 天。更多细节见[发布说明](README.en.md#publication-and-limits)。
