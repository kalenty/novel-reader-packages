#!/usr/bin/env bash
# Termux bootstrap. Packages are verified by APT against the pinned signing key.
set -euo pipefail
nr_main() (
  export LC_ALL=C
  channel=testing no_start=0 configure=0
  if [[ -f ${PREFIX:-}/etc/apt/sources.list.d/novel-reader.list ]]; then
    channel=$(awk '/^[[:space:]]*deb / {print $(NF-1); exit}' "$PREFIX/etc/apt/sources.list.d/novel-reader.list")
  fi
  while (($#)); do
    case "$1" in
      --channel) channel=${2:?missing channel}; shift ;;
      --no-start) no_start=1 ;;
      --configure-only) configure=1 ;;
      *) printf 'Unknown option: %s\n' "$1" >&2; return 2 ;;
    esac
    shift
  done
  [[ $channel == testing || $channel == stable ]] || return 2
  nr_platform
  umask 077
  state="$HOME/.local/share/novel-reader-installer"
  [[ ! -L $state ]] || { echo '安装器目录不能是符号链接。' >&2; return 1; }
  if [[ -d $state && ! -f $state/.installer-owned ]] && [[ -n $(ls -A "$state") ]]; then
    echo '安装器目录已有未知内容，请先人工检查。' >&2; return 1
  fi
  mkdir -p "$state"; chmod 700 "$state"
  touch "$state/.installer-owned"
  log="$state/install-$(date +%Y%m%d-%H%M%S)-$$.log"
  tmp= stopped=0 installing=0 running=0
  tmp=$(mktemp -d "${TMPDIR:-$PREFIX/tmp}/novel-reader-install.XXXXXX")
  trap 'nr_cleanup "$?"' EXIT
  nr_cleanup() {
    local result=$1
    rm -rf "$tmp"
    if ((result)); then
      if ((stopped && !installing && running)); then novel-reader start 9>&- >>"$log" 2>&1 || true; fi
      printf '安装未完成，原始日志：%s\n' "$log" >&2
    fi
  }
  printf '准备安装依赖…\n'
  local -a missing=()
  command -v curl >/dev/null || missing+=(curl)
  command -v flock >/dev/null || missing+=(util-linux)
  command -v tar >/dev/null || missing+=(tar)
  command -v sha256sum >/dev/null || missing+=(coreutils)
  if ((${#missing[@]})); then
    pkg install -y "${missing[@]}" >>"$log" 2>&1 </dev/null
  fi
  exec 9>"$state/install.lock"
  flock -n 9 || { echo '另一个安装器正在运行。' >&2; return 1; }
  printf '验证软件源签名公钥…\n'
  local -a sites=(https://kalenty.github.io/novel-reader-packages https://cnb.cool/7abb8ef3/youce-packages/-/git/raw/main/apt)
  local url host candidate='' installed='' selected='' v key_ready=0
  for url in "${sites[@]}"; do
    if curl -fsSL --connect-timeout 5 --max-time 12 --proto '=https' --proto-redir '=https' "$url/novel-reader.asc" -o "$tmp/key" >>"$log" 2>&1 && nr_key "$tmp/key" >>"$log" 2>&1; then
      key_ready=1
      break
    fi
  done
  ((key_ready)) || { echo '没有通过验证的签名公钥。' >&2; return 1; }
  mkdir -p "$PREFIX/etc/apt/"{keyrings,sources.list.d,preferences.d}
  install -m 644 "$tmp/key" "$PREFIX/etc/apt/keyrings/novel-reader.asc.new"
  mv "$PREFIX/etc/apt/keyrings/novel-reader.asc.new" "$PREFIX/etc/apt/keyrings/novel-reader.asc"
  list="$PREFIX/etc/apt/sources.list.d/novel-reader.list"
  installed=$(dpkg-query -W -f='${Version}' novel-reader 2>/dev/null || true)
  printf '检查可用版本…\n'
  local -a ready=()
  local site_index=0 choice='' opts
  for url in "${sites[@]}"; do
    site_index=$((site_index+1))
    choice="$tmp/site-$site_index.list"
    printf 'deb [arch=aarch64 signed-by=%s/etc/apt/keyrings/novel-reader.asc] %s %s main\n' "$PREFIX" "$url" "$channel" > "$choice"
    opts=(-o "Dir::Etc::sourcelist=$choice" -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0 -o APT::Update::Error-Mode=any -o Acquire::Retries=0 -o Acquire::https::Timeout=8)
    apt-get "${opts[@]}" update >>"$log" 2>&1 </dev/null || continue
    v=$(apt-cache "${opts[@]}" policy novel-reader | awk '/Candidate:/ && !found {print $2; found=1}') || continue
    [[ $v =~ ^[0-9]+\.[0-9]+\.[0-9]+(~(rc|alpha|beta)[0-9]+)?$ ]] || continue
    if [[ -z $candidate ]] || dpkg --compare-versions "$v" gt "$candidate"; then
      candidate=$v
      ready=()
    fi
    if [[ $candidate == "$v" ]]; then ready+=("$choice"); fi
  done
  ((${#ready[@]})) || { echo '暂时无法获取可安装版本。' >&2; return 1; }
  for choice in "${ready[@]}"; do
    opts[1]="Dir::Etc::sourcelist=$choice"
    if ((configure)) || { [[ -n $installed ]] && dpkg --compare-versions "$installed" ge "$candidate"; } ||
       apt-get "${opts[@]}" --download-only -y install "novel-reader=$candidate" >>"$log" 2>&1 </dev/null; then
      selected=$choice
      break
    fi
  done
  [[ -n $selected ]] || { echo '未能下载已验证的软件包。' >&2; return 1; }
  host=$(awk '{print $4}' "$selected")
  host=${host#https://}
  host=${host%%/*}
  cat > "$tmp/pin" <<PINS
Package: novel-reader
Pin: origin "$host"
Pin-Priority: 500

Package: *
Pin: origin "$host"
Pin-Priority: -1
PINS
  install -m 644 "$selected" "$list"
  install -m 644 "$tmp/pin" "$PREFIX/etc/apt/preferences.d/novel-reader"
  ((configure)) && { echo '软件源已配置。'; return 0; }
  if [[ -n $installed ]] && dpkg --compare-versions "$installed" ge "$candidate"; then
    printf '已安装最新或更高版本：%s\n' "$installed"
  else
    if command -v novel-reader >/dev/null; then
      if novel-reader status >>"$log" 2>&1; then running=1; fi
      if ((!running)) && curl -fsS --max-time 2 "http://127.0.0.1:${NOVEL_READER_PORT:-8080}/api/auth" >/dev/null 2>&1; then
        echo '检测到无法识别的运行实例，请手动停止后重试。' >&2; return 1
      fi
      novel-reader stop >>"$log" 2>&1
      stopped=1
    fi
    data=
    data=$(realpath -m "${NOVEL_READER_DATA:-$HOME/.local/share/novel-reader}")
    [[ $data != / && $state != "$data" && $state != "$data/"* ]] || { echo '备份目录不能位于书库中。' >&2; return 1; }
    if [[ -d $data ]]; then
      printf '备份现有数据…\n'
      nr_backup "$data" "$state" >>"$log" 2>&1
    fi
    installing=1
    printf '安装软件包…\n'
    apt-get "${opts[@]}" -y install "novel-reader=$candidate" >>"$log" 2>&1 </dev/null
  fi
  if ((!no_start)); then
    printf '启动阅读器…\n'
    novel-reader start 9>&- >>"$log" 2>&1 </dev/null
  fi
  printf '完成。访问 http://127.0.0.1:%s\n日志：%s\n' "${NOVEL_READER_PORT:-8080}" "$log"
)
nr_platform() {
  [[ ${PREFIX:-} == /data/data/com.termux/files/usr ]] && command -v pkg >/dev/null && [[ $(dpkg --print-architecture) == aarch64 ]] || {
    echo '请在 aarch64 Android Termux 中运行。' >&2; return 1;
  }
}
nr_key() {
  # Pin the entire certificate exported by the release workflow. APT verifies
  # the signed index using only this key, even without a working gpg CLI.
  local checksum
  checksum=$(sha256sum <"$1") || return 1
  [[ ${checksum%% *} == e3ac4a4af5919f0ff1730d50c7fb22ed389890f536b0708da69e1f77d097efea ]] || {
    echo '签名公钥不匹配。' >&2; return 1;
  }
}
nr_backup() {
  local data=$1 state=$2 snapshot
  snapshot=$(mktemp "$state/backup.XXXXXX")
  if ! tar -C "$data" -cf "$snapshot" . || ! tar -tf "$snapshot" >/dev/null; then
    rm -f "$snapshot"; return 1
  fi
  chmod 600 "$snapshot"
  [[ ! -f $state/backup.tar ]] || mv -f "$state/backup.tar" "$state/backup.previous.tar"
  mv "$snapshot" "$state/backup.tar"
}
if [[ -z ${BASH_SOURCE[0]:-} || ${BASH_SOURCE[0]} == "$0" ]]; then nr_main "$@"; fi
