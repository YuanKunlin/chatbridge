#!/usr/bin/env python3
"""只导出微信/QQ聊天记录，不启动搜索、不加载模型。

用法：
  python export_history.py --source wechat --out D:\\chat-history
  python export_history.py --source qq     --out D:\\chat-history
  python export_history.py --source all    --out D:\\chat-history

输出是 spool：每个会话一个 Markdown，加 manifest/fragment。
完整搜索/Agent 功能见仓库根 README。
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = {"wechat": "adapters.wechat", "qq": "adapters.qq"}


def run_source(source: str, args: argparse.Namespace) -> int:
  cmd = [
    sys.executable, "-m", MODULES[source], "export",
    "--spool", str(Path(args.out)),
    "--account", args.account,
  ]
  if args.full:
    cmd.append("--full")
  if args.dry_run:
    cmd.append("--dry-run")
  if args.json:
    cmd.append("--json")

  env = os.environ.copy()
  env["PYTHONPATH"] = str(ROOT) + (
    os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""
  )
  print(f"\n== {source} -> {args.out}", flush=True)
  return subprocess.run(cmd, cwd=str(ROOT), env=env).returncode


def main(argv: list[str] | None = None) -> int:
  ap = argparse.ArgumentParser(
    description="只导出微信/QQ聊天记录到 Markdown spool；不需要搜索内核或模型。",
  )
  ap.add_argument("--source", choices=["wechat", "qq", "all"], default="all")
  ap.add_argument("--out", required=True, help="输出目录（spool）")
  ap.add_argument("--account", default="auto")
  ap.add_argument("--full", action="store_true", help="强制完整重导（谨慎）")
  ap.add_argument("--dry-run", action="store_true", help="只检查配置，不写文件")
  ap.add_argument("--json", action="store_true", help="适配器输出 JSON")
  args = ap.parse_args(argv)

  selected = ["wechat", "qq"] if args.source == "all" else [args.source]
  rc = 0
  for source in selected:
    rc = run_source(source, args) or rc

  if rc == 0 and not args.dry_run:
    print(f"\n完成：{args.out}")
    print("每个会话一个 Markdown；manifest 在输出目录根下。")
    print("要搜索/接入 Agent，再按 README 的‘完整功能’启动 engine。")
  return rc


if __name__ == "__main__":
  sys.exit(main())
