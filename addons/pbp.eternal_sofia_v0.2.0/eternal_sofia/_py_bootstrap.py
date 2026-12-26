# -*- coding: utf-8 -*-
"""
_py_bootstrap.py
================
官方便携式（embeddable）Python 的引导脚本（v0.2.0 起支持多路径注入）。

为什么需要它：
  embeddable Python 目录中的 python312._pth 会让解释器忽略 PYTHONPATH 环境
  变量，因此无法像普通 Python 那样通过 PYTHONPATH 指到 wheel 目录。
  本引导脚本在【进程内】把离线 wheel 解压目录插入 sys.path，再运行真正的
  目标脚本。不修改底座模组、不写注册表、不改系统 PATH。

v0.2.0 llama 变体动态选择：
  第一个参数支持用 os.pathsep（Windows 为 ';'）分隔的多个目录，**按书写顺序
  决定优先级，越靠前优先级越高**（路径1 排在 sys.path 更前面，会遮蔽后面的
  同名包）。GPU 启动时传“CUDA 变体目录;公共 pylibs 目录”，确保 CUDA 版
  llama_cpp 覆盖公共 pylibs 里的 CPU 版：
    python.exe _py_bootstrap.py "<variant_dir>;<pylibs_dir>" <target> [args...]
  本机 Python 注入变体时也可只传一个目录（variant_dir）。

用法：
    python.exe _py_bootstrap.py <path1[;path2;...]> <target_script> [target_args...]
"""
import os
import runpy
import sys


def main():
    if len(sys.argv) < 3:
        print("usage: _py_bootstrap.py <pylibs_dir[;more]...> <target_script> [args...]",
              file=sys.stderr)
        sys.exit(2)
    raw_paths = sys.argv[1]
    target = os.path.abspath(sys.argv[2])
    rest = sys.argv[3:]

    # 按书写顺序构造高优先级头部：目标脚本目录 -> path1 -> path2 -> ...
    head = []
    target_dir = os.path.dirname(target)
    if target_dir:
        head.append(target_dir)
    seen = set(head)
    for p in raw_paths.split(os.pathsep):
        p = p.strip()
        if not p:
            continue
        p = os.path.abspath(p)
        if os.path.isdir(p) and p not in seen:
            head.append(p)
            seen.add(p)

    # 把头部统一前置，并从原有 sys.path 中移除重复项，保证第一个路径优先级最高
    head_set = set(head)
    sys.path = head + [p for p in sys.path if p not in head_set]

    sys.argv = [target] + rest
    runpy.run_path(target, run_name="__main__")


if __name__ == "__main__":
    main()
