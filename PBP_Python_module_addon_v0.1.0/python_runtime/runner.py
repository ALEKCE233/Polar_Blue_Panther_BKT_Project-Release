# -*- coding: utf-8 -*-
"""
python_runtime/runner.py —— v2.4.0 便携 Python 运行环境入口
================================================================
符合 v2.4.0 Addon 协议：__init__(self, registry, host_app)

本模组为 base（底层）外挂模组：
  - can_disable=false，不可热插拔
  - 运行时启动守护子程序，保持文件句柄占用，防止运行时被删除
  - 安全模式下自动使用本模组的便携 Python 环境
"""
import os
import sys
import subprocess
import logging

logger = logging.getLogger("python_runtime")
if not logger.handlers:
    logger.addHandler(logging.NullHandler())


class PythonRuntime:
    """便携 Python 运行环境 Addon 入口"""

    def __init__(self, registry, host_app):
        self.registry = registry
        self.host_app = host_app
        self.namespace = "pbp.addons.python_runtime"
        self.addon_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.embed_dir = os.path.join(self.addon_dir, "python-3.12.0-embed-amd64")
        self.python_exe = os.path.join(self.embed_dir, "python.exe")
        self._guard_proc = None

    def on_load(self):
        """Addon 加载时：注册接口 + 启动守护子程序"""
        # 注册接口
        self.registry.register(self.namespace, "get_python_path", self._get_python_path)
        self.registry.register(self.namespace, "is_available", self._is_available)
        self.registry.register(self.namespace, "get_info", self._get_info)

        # 启动守护子程序：保持文件句柄占用
        self._start_guard()

        logger.info("PythonRuntime addon loaded: %s", self.python_exe)

    def on_unload(self):
        """卸载时停止守护子程序"""
        self._stop_guard()
        self.registry.unregister_namespace(self.namespace)

    # ------------------------------------------------------------------
    # 注册接口
    # ------------------------------------------------------------------
    def _get_python_path(self):
        """返回便携 Python 可执行文件路径"""
        return self.python_exe if os.path.isfile(self.python_exe) else None

    def _is_available(self):
        """检查便携 Python 是否可用"""
        return os.path.isfile(self.python_exe)

    def _get_info(self):
        """返回模组信息"""
        return {
            "python_exe": self.python_exe,
            "embed_dir": self.embed_dir,
            "version": "3.12.0",
            "arch": "win_amd64",
            "base_module": True,
            "no_hotswap": True,
        }

    # ------------------------------------------------------------------
    # 守护子程序：保持文件占用，防止运行时删除
    # ------------------------------------------------------------------
    def _start_guard(self):
        """启动守护子程序，保持 addon 目录文件句柄占用"""
        try:
            guard_script = os.path.join(self.addon_dir, "python_runtime", "_guard.py")
            if not os.path.isfile(guard_script):
                return
            self._guard_proc = subprocess.Popen(
                [sys.executable, guard_script, self.addon_dir],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
            logger.info("Guard process started: pid=%s", self._guard_proc.pid)
        except Exception as e:
            logger.warning("Failed to start guard: %s", e)

    def _stop_guard(self):
        """停止守护子程序"""
        if self._guard_proc:
            try:
                self._guard_proc.terminate()
                self._guard_proc.wait(timeout=3)
            except Exception:
                try:
                    self._guard_proc.kill()
                except Exception:
                    pass
            self._guard_proc = None
