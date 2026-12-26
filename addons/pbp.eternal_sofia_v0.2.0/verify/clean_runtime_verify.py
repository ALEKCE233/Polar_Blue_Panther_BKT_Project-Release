# -*- coding: utf-8 -*-
"""干净白板机模拟验证：在不依赖 System32 的 VC++ redist 前提下，
验证各 llama DLL 目录是否自带运行库（重点 vcomp140.dll / msvcp140.dll）。

每个目标目录用独立子进程（避免同一进程加载两套 ggml 触发断言）。
子进程用 LoadLibraryEx 受限搜索（不含 SYSTEM32/DEFAULT_DIRS），只允许
DLL 自身目录 + add_dll_directory + 应用目录，再用 EnumProcessModulesEx
确认 vcomp140/msvcp140 实际来自 addon lib（等价于未装 redist 的干净机器）。

用法：
    python verify/clean_runtime_verify.py            # 用当前解释器
    <便携python> verify/clean_runtime_verify.py       # 推荐：用嵌入式 Python 验证
"""
import os
import sys
import subprocess
import ctypes

F_DLL_LOAD_DIR = 0x00000100
F_USER_DIRS = 0x00000400
F_APP_DIR = 0x00000200
FLAGS = F_DLL_LOAD_DIR | F_USER_DIRS | F_APP_DIR
LIST_MODULES_ALL = 0x03
LIST_MODULES_64BIT = 0x010


def addon_root_from_here():
    cur = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(cur, "manifest.json")):
            return cur
        cur = os.path.dirname(cur)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def child(dll_dir):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    k32.AddDllDirectory.restype = ctypes.c_void_p
    k32.LoadLibraryExW.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_uint32]
    k32.LoadLibraryExW.restype = ctypes.c_void_p
    psapi.EnumProcessModulesEx.argtypes = [
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p), ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_uint32), ctypes.c_uint32]
    psapi.GetModuleFileNameExW.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint32]

    k32.AddDllDirectory(dll_dir)
    h = k32.LoadLibraryExW(os.path.join(dll_dir, "ggml-base.dll"), None, FLAGS)
    if not h:
        print("LOADFAIL err=%d" % ctypes.get_last_error())
        return 2

    wanted = ("vcomp140.dll", "msvcp140.dll", "vcruntime140.dll",
              "vcruntime140_1.dll", "ggml-base.dll")
    arr = (ctypes.c_void_p * 1024)()
    needed = ctypes.c_uint32()
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    proc = k32.GetCurrentProcess()
    found = {}
    if psapi.EnumProcessModulesEx(proc, arr, ctypes.sizeof(arr),
                                 ctypes.byref(needed),
                                 LIST_MODULES_ALL | LIST_MODULES_64BIT):
        count = min(needed.value // ctypes.sizeof(ctypes.c_void_p), 1024)
        buf = ctypes.create_unicode_buffer(1024)
        for i in range(count):
            n = psapi.GetModuleFileNameExW(proc, arr[i], buf, 1024)
            if n:
                base = os.path.basename(buf.value).lower()
                if base in wanted:
                    found[base] = buf.value
    py_dir = os.path.dirname(sys.executable)
    for w in wanted:
        p = found.get(w.lower())
        if p:
            loc = os.path.dirname(p)
            if os.path.normcase(loc) == os.path.normcase(dll_dir):
                tag = "addon lib"
            elif os.path.normcase(loc) == os.path.normcase(py_dir):
                tag = "python app dir(嵌入式自带)"
            else:
                tag = "外部:" + p + " !!"
            print("  %-18s <- %s" % (w, tag))
        else:
            print("  %-18s <- 未加载" % w)

    def in_addon(w):
        p = found.get(w.lower())
        return bool(p) and os.path.normcase(os.path.dirname(p)) == os.path.normcase(dll_dir)

    decisive = in_addon("vcomp140.dll") and in_addon("msvcp140.dll")
    vc_ok = "vcruntime140.dll" in found and "vcruntime140_1.dll" in found
    print("LOADOK decisive(vcomp+msvcp local)=%s vcrt_present=%s" % (decisive, vc_ok))
    return 0 if (decisive and vc_ok) else 3


def main():
    if "--dir" in sys.argv:
        return child(sys.argv[sys.argv.index("--dir") + 1])

    root = addon_root_from_here()
    sys.path.insert(0, root)
    from eternal_sofia.python_env_detector import PythonEnvDetector
    det = PythonEnvDetector(registry=None, addon_root=root)
    det._deploy_runtime_sweep()
    overall = True
    for d in det._llama_lib_targets():
        if not os.path.isfile(os.path.join(d, "ggml-base.dll")):
            continue
        is_cuda = "cuda12" in d
        print("\n=== %s ===" % d.replace(root, "<addon>"))
        r = subprocess.run([sys.executable, os.path.abspath(__file__),
                            "--dir", d], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode == 0:
            continue
        if r.returncode == 2 and is_cuda:
            print("  (cuda12 受限于 nvcuda 缺失属预期，CPU 机不使用该变体)")
        else:
            print("  非预期失败 rc=%d %s" % (r.returncode, r.stderr.strip()))
            overall = False
    print("\n=== 总结 ===")
    print("CPU 路径运行库自洽:", "PASS" if overall else "FAIL")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
