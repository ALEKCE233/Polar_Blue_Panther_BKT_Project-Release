# -*- coding: utf-8 -*-
"""递归 PE 导入遍历器（只读诊断）。

定位 llama.cpp 打包目录中“被引用但同目录/包内缺失、且非系统”的 DLL——
专门用于干净白板机（未装 VC++ redist）排查 vcomp140/msvcp140 等隐式依赖。

用法（任何位置均可，自动向上查找 manifest.json 定位 addon 根）：
    python verify/pe_imports.py
扫描 work/pylibs/bin、work/pylibs/llama_cpp/lib、work/variants/{cpu,cuda12}/。
"""
import os
import struct


def addon_root_from_here():
    cur = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(cur, "manifest.json")):
            return cur
        cur = os.path.dirname(cur)
    # 兜底：默认脚本位于 verify/，addon 根为上一级
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_imports(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        return None, f"read-fail {e}"
    if data[:2] != b"MZ":
        return None, "not-MZ"
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 24 > len(data) or data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        return None, "bad-PE-sig"
    coff = e_lfanew + 4
    machine, nsec, _, _, _, opt_size, _ = struct.unpack_from("<HHIIIHH", data, coff)
    opt = coff + 20
    magic = struct.unpack_from("<H", data, opt)[0]
    is64 = magic == 0x20B
    dd_off = opt + (112 if is64 else 96)
    imp_rva, imp_size = struct.unpack_from("<II", data, dd_off + 8)
    sec_off = opt + opt_size
    sections = []
    for i in range(nsec):
        s = sec_off + i * 40
        name = data[s:s + 8].rstrip(b"\x00").decode("ascii", "replace")
        vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", data, s + 8)
        sections.append((vaddr, vsize, raddr, rsize, name))

    def rva2off(rva):
        for vaddr, vsize, raddr, rsize, _ in sections:
            if vaddr <= rva < vaddr + max(vsize, rsize):
                return raddr + (rva - vaddr)
        return None

    imports = []
    if imp_rva == 0:
        return [], None
    off = rva2off(imp_rva)
    if off is None:
        return None, "import-rva-unmapped"
    i = 0
    while True:
        desc = data[off + i * 20: off + i * 20 + 20]
        if len(desc) < 20:
            break
        oft, tds, fwd, name_rva, fta = struct.unpack_from("<IIIII", desc)
        if name_rva == 0 and oft == 0:
            break
        noff = rva2off(name_rva)
        if noff is not None:
            end = data.find(b"\x00", noff)
            imports.append(data[noff:end].decode("ascii", "replace").lower())
        i += 1
    return imports, None


def is_system_dll(name):
    n = name.lower()
    if n.startswith(("api-ms-win-", "api-ms-", "ext-ms-")):
        return True
    # VC 运行库不算系统（必须随包）：msvcp/vcruntime/vcomp/concrt
    if n.startswith(("msvcp", "vcruntime", "vcomp", "concrt")):
        return False
    sys_set = {
        "kernel32.dll", "user32.dll", "advapi32.dll", "ole32.dll", "oleaut32.dll",
        "shell32.dll", "msvcrt.dll", "ntdll.dll", "ws2_32.dll", "gdi32.dll",
        "comdlg32.dll", "bcrypt.dll", "secur32.dll", "userenv.dll", "version.dll",
        "psapi.dll", "dbghelp.dll", "iphlpapi.dll", "setupapi.dll", "shlwapi.dll",
        "rpcrt4.dll", "comctl32.dll", "winmm.dll", "crypt32.dll", "normaliz.dll",
        "usp10.dll", "winhttp.dll", "imm32.dll", "powrprof.dll", "msv1_0.dll",
        "netapi32.dll", "wtsapi32.dll", "ucrtbase.dll", "nvcuda.dll",
    }
    return n in sys_set


def walk(root_label, dirs):
    bundled = {}
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.lower().endswith((".dll", ".pyd")):
                bundled[fn.lower()] = os.path.join(d, fn)
    print(f"\n================ {root_label} ================")
    print(f"扫描目录: {dirs}")
    print(f"包内 DLL 共 {len(bundled)} 个:")
    for k in sorted(bundled):
        print("   ", k)
    missing = {}
    all_ext = {}
    for name, path in sorted(bundled.items()):
        imp, err = parse_imports(path)
        if err:
            print(f"[!] 解析失败 {name}: {err}")
            continue
        ext = [x for x in imp if not is_system_dll(x)]
        all_ext[name] = ext
        for dep in ext:
            if dep not in bundled:
                missing.setdefault(dep, []).append(name)
    print("\n--- 每个 DLL 的非系统导入（含 VC 运行库 / 包内依赖）---")
    for name in sorted(all_ext):
        print(f"  {name:22s} -> {all_ext[name]}")
    print("\n=== 缺失（被引用但包内/同目录没有，且非系统）===")
    if not missing:
        print("  无（VC 运行库也都在包里或同目录）")
    for dep, who in sorted(missing.items()):
        print(f"  缺 {dep:22s}  被 {who} 需要")
    return missing


if __name__ == "__main__":
    root = addon_root_from_here()
    work = os.path.join(root, "work")
    pylibs = os.path.join(work, "pylibs")
    walk("主包 pylibs/bin", [os.path.join(pylibs, "bin")])
    walk("主包 pylibs/llama_cpp/lib (loader 实际加载点)",
         [os.path.join(pylibs, "llama_cpp", "lib")])
    for v in ("cpu", "cuda12"):
        vd = os.path.join(work, "variants", v, "llama_cpp", "lib")
        if os.path.isdir(vd):
            walk(f"变体 {v}/llama_cpp/lib", [vd])
