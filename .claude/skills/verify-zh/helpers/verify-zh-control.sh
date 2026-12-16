#!/usr/bin/env bash
# 验证 matt-pocock-zh 命令行脚本的辅助脚本；随 .claude/skills/verify-zh 一起分发。
# 用法：
#   verify-zh-control.sh python                       打印带 PyYAML 的 Python 路径；缺失时在缓存目录建一次性 venv
#   verify-zh-control.sh isolate <RUN_DIR> [REPO]     把仓库复制到 RUN_DIR/instance（不含 .git），写入运行标记
#   verify-zh-control.sh doctor [INSTANCE]            只读检查解释器与实例结构，默认检查当前仓库
#   verify-zh-control.sh cleanup <RUN_DIR>            只删除带运行标记的 RUN_DIR；不碰证据目录
set -euo pipefail

CACHE_ROOT="${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}"
VENV_DIR="$CACHE_ROOT/venv"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DEFAULT_REPO="$(cd "$SCRIPT_DIR/../../../.." && pwd)"

die() {
  echo "FAIL  $*" >&2
  exit 1
}

ok() {
  echo "PASS  $*"
}

has_yaml() {
  [ -x "$1" ] || return 1
  "$1" -c 'import yaml' >/dev/null 2>&1
}

existing_python() {
  local candidate path
  if [ -n "${VERIFY_ZH_PYTHON:-}" ]; then
    has_yaml "$VERIFY_ZH_PYTHON" && { printf '%s\n' "$VERIFY_ZH_PYTHON"; return 0; }
  fi
  if has_yaml "$VENV_DIR/bin/python"; then
    printf '%s\n' "$VENV_DIR/bin/python"
    return 0
  fi
  for candidate in python3 python; do
    command -v "$candidate" >/dev/null 2>&1 || continue
    path="$(command -v "$candidate")"
    if has_yaml "$path"; then
      printf '%s\n' "$path"
      return 0
    fi
  done
  return 1
}

cmd_python() {
  local found=""
  if found="$(existing_python)"; then
    printf '%s\n' "$found"
    return 0
  fi
  mkdir -p "$CACHE_ROOT"
  if [ -x "$VENV_DIR/bin/python" ]; then
    rm -rf "$VENV_DIR"
  fi
  if command -v uv >/dev/null 2>&1; then
    uv venv --python python3 "$VENV_DIR" >&2
    uv pip install --python "$VENV_DIR/bin/python" pyyaml >&2
  else
    command -v python3 >/dev/null 2>&1 || die "找不到 python3，也找不到 uv，无法创建验证环境"
    python3 -m venv "$VENV_DIR" >&2
    "$VENV_DIR/bin/python" -m pip install --quiet pyyaml >&2
  fi
  has_yaml "$VENV_DIR/bin/python" || die "一次性环境创建后仍无法 import yaml"
  printf '%s\n' "$VENV_DIR/bin/python"
}

cmd_isolate() {
  local run_dir="${1:-}" repo="${2:-$DEFAULT_REPO}"
  [ -n "$run_dir" ] || die "用法：verify-zh-control.sh isolate <RUN_DIR> [REPO]"
  [ -d "$repo/scripts" ] || die "仓库目录无效（缺 scripts/）：$repo"
  if [ -e "$run_dir" ]; then
    die "RUN_DIR 已存在，拒绝覆盖：$run_dir"
  fi
  mkdir -p "$run_dir/instance"
  tar -C "$repo" --exclude .git -cf - . | tar -C "$run_dir/instance" -xf -
  : > "$run_dir/.verify-zh-run"
  ok "一次性实例：$run_dir/instance"
}

cmd_doctor() {
  local target="${1:-$DEFAULT_REPO}"
  local failures=0
  local found=""

  if found="$(existing_python)"; then
    ok "Python 解释器可用：$found ($("$found" --version 2>&1))"
  else
    echo "FAIL  未找到带 PyYAML 的 Python（先运行 verify-zh-control.sh python）" >&2
    failures=$((failures + 1))
  fi

  local required=(
    "scripts/verify_zh.py"
    "scripts/deploy_zh.py"
    "中文版本"
    "英文版本"
    ".githooks/pre-commit"
    "README.md"
  )
  local item
  for item in "${required[@]}"; do
    if [ -e "$target/$item" ]; then
      ok "存在：$item"
    else
      echo "FAIL  缺少：$target/$item" >&2
      failures=$((failures + 1))
    fi
  done

  if [ -f "$target/.githooks/pre-commit" ]; then
    if [ -x "$target/.githooks/pre-commit" ]; then
      ok "可执行：.githooks/pre-commit"
    else
      echo "FAIL  .githooks/pre-commit 没有可执行权限，git 会忽略该钩子；执行 chmod +x .githooks/pre-commit" >&2
      failures=$((failures + 1))
    fi
  fi

  if [ -d "$target/中文版本" ] && [ -d "$target/英文版本" ]; then
    local zh_skills en_buckets
    zh_skills="$(find "$target/中文版本" -name SKILL.md -type f | wc -l | tr -d ' ')"
    en_buckets="$(find "$target/英文版本" -maxdepth 1 -mindepth 1 -type d | wc -l | tr -d ' ')"
    echo "INFO  中文版本 SKILL.md 数量：$zh_skills；英文版本顶层桶数量：$en_buckets"
    if [ "$zh_skills" -eq 0 ]; then
      echo "FAIL  中文版本下没有任何 SKILL.md" >&2
      failures=$((failures + 1))
    fi
  fi

  if [ "$failures" -ne 0 ]; then
    echo "Doctor 结果：$failures 项失败" >&2
    return 1
  fi
  echo "Doctor 结果：通过"
}

cmd_cleanup() {
  local run_dir="${1:-}"
  [ -n "$run_dir" ] || die "用法：verify-zh-control.sh cleanup <RUN_DIR>"
  [ -f "$run_dir/.verify-zh-run" ] || die "拒绝删除：$run_dir 不是带 .verify-zh-run 标记的运行目录"
  [ "$run_dir" != "/" ] || die "拒绝删除根目录"
  rm -rf "$run_dir"
  ok "已清理运行目录：$run_dir"
}

cmd="${1:-}"
[ -n "$cmd" ] || die "缺少子命令（python | isolate | doctor | cleanup）"
shift
case "$cmd" in
  python) cmd_python "$@" ;;
  isolate) cmd_isolate "$@" ;;
  doctor) cmd_doctor "$@" ;;
  cleanup) cmd_cleanup "$@" ;;
  *) die "未知子命令：$cmd" ;;
esac
