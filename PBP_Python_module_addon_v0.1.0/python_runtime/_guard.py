# -*- coding: utf-8 -*-
"""
python_runtime/_guard.py —— 守护子程序
================================================================
保持 addon 目录文件句柄占用，防止运行时被删除。
主程序退出时自动终止。
"""
import os
import sys
import time


def main():
    if len(sys.argv) < 2:
        return
    addon_dir = sys.argv[1]
    # 打开目录句柄保持占用
    try:
        # 打开 python.exe 文件句柄保持占用
        python_exe = os.path.join(addon_dir, "python-3.12.0-embed-amd64", "python.exe")
        fh = open(python_exe, "rb")
        # 保持占用直到主程序退出
        while True:
            time.sleep(60)
    except Exception:
        pass


if __name__ == "__main__":
    main()
