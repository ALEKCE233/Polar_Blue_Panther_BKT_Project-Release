#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PBP Eternal-Sofia backend staged diagnostic (pure stdlib).
分阶段、子进程隔离，定位 llama_backend_init 在老机型上崩在哪一步。

用法（用底座便携 Python）：
  python diagnose_backend.py --lib <...llama_cpp/lib 的绝对路径>
每个阶段在独立子进程跑；access violation 会让该阶段进程以 0xC0000005 退出。
"""
import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys

STAGES = [
    "load_base", "load_cpu", "load_ggml", "load_llama",
    "cpu_has", "cpu_init", "cpu_reg", "backend_load_all",
    "llama_backend_init", "winmode_load",
    "import_ggml", "import_mtmd", "import_only", "import_backend",
    "preload_import",
]


def module_path(dll, name):
    h = ctypes.windll.kernel32.GetModuleHandleW(name)
    if not h:
        return None
    buf = ctypes.create_unicode_buffer(1024)
    ctypes.windll.kernel32.GetModuleFileNameW(h, buf, 1024)
    return buf.value


def run_stage(stage, lib):
    os.add_dll_directory(lib)
    os.environ["PATH"] = lib + os.pathsep + os.environ["PATH"]
    base = os.path.join(lib, "ggml-base.dll")
    cpu = os.path.join(lib, "ggml-cpu.dll")
    ggl = os.path.join(lib, "ggml.dll")
    lma = os.path.join(lib, "llama.dll")

    if stage == "load_base":
        b = ctypes.CDLL(base)
        print("ggml-base loaded from:", b._name)
    elif stage == "load_cpu":
        c = ctypes.CDLL(cpu)
        print("ggml-cpu loaded from:", c._name)
    elif stage == "load_ggml":
        g = ctypes.CDLL(ggl)
        print("ggml loaded from:", g._name)
    elif stage == "load_llama":
        l = ctypes.CDLL(lma)
        print("llama loaded from:", l._name)
    elif stage == "cpu_has":
        c = ctypes.CDLL(cpu)
        feats = ["sse3", "ssse3", "bmi2", "fma", "f16c", "avx", "avx2",
                 "avx512", "avx512_vbmi", "avx512_vnni", "avx_vnni",
                 "avx512_bf16", "matmul_int8", "llamafile"]
        for f in feats:
            fn = getattr(c, "ggml_cpu_has_" + f, None)
            if fn is not None:
                fn.restype = ctypes.c_int
                print("  ggml_cpu_has_%-14s = %d" % (f, fn()))
    elif stage == "cpu_init":
        c = ctypes.CDLL(cpu)
        c.ggml_cpu_init.restype = None
        c.ggml_cpu_init()
        print("ggml_cpu_init() returned OK")
    elif stage == "cpu_reg":
        c = ctypes.CDLL(cpu)
        c.ggml_backend_cpu_reg.restype = ctypes.c_void_p
        r = c.ggml_backend_cpu_reg()
        print("ggml_backend_cpu_reg() -> reg ptr = %s" % hex(r) if r else
              "ggml_backend_cpu_reg() -> NULL !!!")
    elif stage == "backend_load_all":
        g = ctypes.CDLL(ggl)
        g.ggml_backend_load_all.restype = ctypes.c_int
        n = g.ggml_backend_load_all()
        print("ggml_backend_load_all() registered %d backend(s)" % n)
    elif stage == "llama_backend_init":
        l = ctypes.CDLL(lma)
        l.llama_backend_init.restype = None
        l.llama_backend_init()
        print("llama_backend_init() returned OK")
    elif stage == "winmode_load":
        l = ctypes.CDLL(lma, winmode=0)
        l.llama_backend_init.restype = None
        l.llama_backend_init()
        print("winmode=0 load + llama_backend_init OK")
    else:
        # import stages: locate llama_cpp package dir
        pkg = os.path.dirname(lib)  # .../variants/cpu/llama_cpp
        sys.path.insert(0, os.path.dirname(pkg))
        import traceback
        try:
            if stage == "preload_import":
                # 复刻 llm_server._preload_llama_dlls：默认 winmode 预载全部依赖，
                # 再用包（winmode=0）加载，验证命中已加载实例
                import ctypes
                for q in list(sys.path):
                    if not q:
                        continue
                    qlib = os.path.join(q, "llama_cpp", "lib")
                    if os.path.exists(os.path.join(qlib, "llama.dll")):
                        os.add_dll_directory(qlib)
                        for name in ("ggml-base.dll", "ggml-cpu.dll", "ggml.dll",
                                     "llama.dll", "mtmd.dll"):
                            full = os.path.join(qlib, name)
                            if os.path.exists(full):
                                ctypes.CDLL(full)
                        print("preloaded from:", qlib)
                        break
                import llama_cpp
                llama_cpp.llama_backend_init()
                print("preload + import + backend_init OK")
            elif stage == "import_ggml":
                import llama_cpp._ggml as g
                print("import llama_cpp._ggml OK, libggml =", g.libggml._name)
            elif stage == "import_mtmd":
                import llama_cpp.mtmd_cpp as m
                print("import llama_cpp.mtmd_cpp OK")
            elif stage == "import_only":
                import llama_cpp
                print("import llama_cpp OK, version =", llama_cpp.__version__)
            elif stage == "import_backend":
                import llama_cpp
                llama_cpp.llama_backend_init()
                print("import llama_cpp + llama_backend_init OK")
        except Exception:
            print(">>> EXCEPTION in %s:" % stage)
            traceback.print_exc()


def main():
    lib = None
    if "--lib" in sys.argv:
        lib = sys.argv[sys.argv.index("--lib") + 1]
    stage = None
    for a in sys.argv[1:]:
        if a in STAGES:
            stage = a
    lib = os.path.abspath(lib)
    if stage:
        run_stage(stage, lib)
        return 0
    # master: spawn one subprocess per stage
    print("lib dir:", lib)
    print("python :", sys.executable)
    me = os.path.abspath(__file__)
    for st in STAGES:
        try:
            p = subprocess.run(
                [sys.executable, me, "--lib", lib, st],
                capture_output=True, text=True, timeout=60)
            out = (p.stdout or "").strip()
            err = (p.stderr or "").strip().splitlines()
            tail = err[-1] if err else ""
            if p.returncode == 0:
                print("[OK ] %-20s %s" % (st, out))
            elif p.returncode == 0xC0000005 or p.returncode == 3221225477:
                print("[CRASH access-violation] %s  %s" % (st, tail))
            else:
                print("[FAIL rc=%d] %-14s %s | %s" % (p.returncode, st, out, tail))
        except subprocess.TimeoutExpired:
            print("[TIMEOUT] %s" % st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
