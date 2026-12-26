# -*- coding: utf-8 -*-
"""
PBP Chart3D (pbp.chart3d) 模组结构自检
用法: python verify_chart3d.py
退出码: 0 全部通过；1 存在失败项。
仅做静态结构/清单/关键元素校验，不修改任何文件。
"""
import os
import sys
import json
import shutil
import subprocess
import py_compile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []
PASS = []


def ok(cond, msg):
    (PASS if cond else FAIL).append(msg)


def read_text(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return None
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


# ---------- 1. manifest ----------
manifest_text = read_text("manifest.json")
manifest = None
if manifest_text:
    try:
        manifest = json.loads(manifest_text)
        ok(True, "manifest.json 为合法 JSON")
    except Exception as e:
        ok(False, "manifest.json 不是合法 JSON: %s" % e)
else:
    ok(False, "缺少 manifest.json")

required = {
    "addon_id": "pbp.chart3d",
    "addon_version": "0.1.0",
    "schema_version": "2.4.0",
    "addon_type": "module_addon",
    "entry_point": "chart3d_engine.addon_entry:Chart3DAddon",
    "registry_namespace": "pbp.addons.chart3d",
}
if manifest:
    for key, expect in required.items():
        ok(manifest.get(key) == expect,
           "manifest.%s == %r (实际 %r)" % (key, expect, manifest.get(key)))
    ok(manifest.get("official") is True, "manifest.official == true")
    ok(bool(manifest.get("signature")), "manifest.signature 非空")
    perms = manifest.get("permissions") or []
    for p in ("read_bkt_result", "render_canvas", "export_file"):
        ok(p in perms, "manifest.permissions 含 %s" % p)
    ui = manifest.get("ui") or {}
    ok(ui.get("kind") == "panel" and ui.get("panel") == "ui/panel.html",
       "ui.kind=panel 且 ui.panel=ui/panel.html")
    expect_scripts = ["ui/c3d_math.js", "ui/c3d_canvas.js",
                      "ui/c3d_svg.js", "ui/c3d_html.js", "ui/panel.js"]
    ok(ui.get("scripts") == expect_scripts,
       "ui.scripts 顺序为 %s" % expect_scripts)

# ---------- 2. 文件存在性 ----------
need_files = [
    "README_PBP_chart3d.md", "LICENSE",
    "chart3d_engine/__init__.py", "chart3d_engine/addon_entry.py",
    "ui/panel.html", "ui/c3d_math.js", "ui/c3d_canvas.js",
    "ui/c3d_svg.js", "ui/c3d_html.js", "ui/panel.js",
]
for rel in need_files:
    ok(os.path.isfile(os.path.join(ROOT, rel)), "存在文件 %s" % rel)

# ---------- 3. Python 编译 + 入口方法 ----------
entry = os.path.join(ROOT, "chart3d_engine", "addon_entry.py")
if os.path.isfile(entry):
    try:
        py_compile.compile(entry, doraise=True)
        ok(True, "addon_entry.py 可被 py_compile 编译")
    except Exception as e:
        ok(False, "addon_entry.py 编译失败: %s" % e)
    src = read_text("chart3d_engine/addon_entry.py") or ""
    for meth in ("get_version", "get_chart_types", "get_permissions",
                 "build_matrix", "describe"):
        ok(("def %s" % meth) in src, "后端方法 %s 已定义" % meth)
    for t in ("scatter3d", "bar3d", "surface3d"):
        ok(t in src, "后端支持图类型 %s" % t)

# ---------- 4. 前端关键元素 ----------
panel_html = read_text("ui/panel.html") or ""
for el in ("c3d_type", "c3d_student", "c3d_cap", "c3d_zoom", "c3d_grid",
           "c3d_canvas", "c3d_exp_html", "c3d_exp_svg", "c3d_exp_png",
           "c3d_exp_json", "scatter3d", "bar3d", "surface3d"):
    ok(el in panel_html, "panel.html 含 %s" % el)
# 样式作用域隔离
ok("[data-addon=\"pbp.chart3d\"]" in panel_html,
   "panel.html 样式带 [data-addon] 作用域")

math_js = read_text("ui/c3d_math.js") or ""
for sym in ("normalize", "buildFrame", "Camera", "scatter3d", "bar3d", "surface3d"):
    ok(sym in math_js, "c3d_math.js 含 %s" % sym)

svg_js = read_text("ui/c3d_svg.js") or ""
ok("<?xml" in svg_js and "<svg" in svg_js, "c3d_svg.js 生成独立 SVG 文档")
canvas_js = read_text("ui/c3d_canvas.js") or ""
ok("toDataURL" in canvas_js and "image/png" in canvas_js,
   "c3d_canvas.js 导出 PNG dataURL")

html_js = read_text("ui/c3d_html.js") or ""
ok("frameToInteractiveHtml" in html_js,
   "c3d_html.js 定义 frameToInteractiveHtml")
for sym in ("pointerdown", "pointermove", "wheel", "hitAt",
           "frameToSvg", "btnReset"):
    ok(sym in html_js, "c3d_html.js 交互向量含 %s" % sym)
# 导出的 HTML 必须单文件、可离线：数据内联且无外部 http(s) 资源引用
ok("http://" not in html_js and "https://" not in html_js,
   "c3d_html.js 不引用任何外部网络资源（单文件离线）")

panel_js = read_text("ui/panel.js") or ""
ok("c3d_exp_html" in panel_js and "frameToInteractiveHtml" in panel_js,
   "panel.js 已接入可交互 HTML 导出按钮")

# 纯前端：不应声明对 python runtime 的依赖
if manifest:
    deps = json.dumps(manifest.get("dependencies", []), ensure_ascii=False)
    ok("python_runtime" not in deps and "python" not in deps.lower(),
       "未声明对 Python 运行时的依赖（纯前端模组）")

# ---------- 5. 可选：node 语法检查 ----------
node = shutil.which("node")
if node:
    for js in ("ui/c3d_math.js", "ui/c3d_canvas.js",
               "ui/c3d_svg.js", "ui/c3d_html.js", "ui/panel.js"):
        p = os.path.join(ROOT, js)
        try:
            r = subprocess.run([node, "--check", p], capture_output=True,
                               text=True, timeout=30)
            ok(r.returncode == 0, "node --check %s%s" %
               (js, ("" if r.returncode == 0 else ": " + r.stderr.strip())))
        except Exception as e:
            ok(False, "node --check %s 执行异常: %s" % (js, e))
else:
    print("[提示] 未检测到 node，跳过 JS 语法检查（不影响 Python 侧校验）。")

# ---------- 汇总 ----------
print("=" * 64)
print("PBP Chart3D 模组自检：%s" % ROOT)
print("=" * 64)
for m in PASS:
    print("  [PASS] " + m)
for m in FAIL:
    print("  [FAIL] " + m)
print("-" * 64)
print("通过 %d 项，失败 %d 项。" % (len(PASS), len(FAIL)))
if FAIL:
    print("结果：存在失败项，请修复后再发布。")
    sys.exit(1)
print("结果：全部通过。")
sys.exit(0)
