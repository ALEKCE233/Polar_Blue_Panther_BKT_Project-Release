import os

runner_path = os.path.join(r'C:\Users\20132\Doubao\chats\2026-09-16\Polar_Blue_Panther_BKT_Project\bkt_app_v241\addons\PBP_bkt_grey_box_addon_v0.1.0\grey_box_engine', 'grey_box_runner.py')
with open(runner_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. 替换掉调用 bkt.predict 的代码
old_call = '''                # 调用 bkt.predict（只 predict，不 fit）
                try:
                    trace = registry.call("bkt.predict", [seq], student_params)
                    # bkt.predict 返回 list of traces，取第一个
                    if trace and isinstance(trace, list) and len(trace) > 0:
                        student_trace = trace[0]
                    else:
                        student_trace = trace
                except Exception:
                    # 如果 predict 失败，使用基础结果中的 trace
                    student_trace = result.get("traces", {}).get(student_id, {}).get(module_name, [])'''

new_call = '''                # 本地 BKT 预测（纯计算，不走 HTTP，避免双进程架构下的性能问题）
                student_trace = self._local_bkt_predict(seq, student_params)'''

content = content.replace(old_call, new_call)

# 2. 添加 _local_bkt_predict 静态方法（在 _prob_to_grade_simple 之前）
old_grade = '''    @staticmethod
    def _prob_to_grade_simple(p: float) -> str:'''

new_grade = '''    @staticmethod
    def _local_bkt_predict(seq, params):
        """本地 BKT 掌握概率递推（纯计算，不走 HTTP）。
        
        与内核 bkt.predict 逻辑完全一致，但直接在 Addon 内计算，
        避免双进程架构下每个学生一次 HTTP 请求的性能问题。
        """
        try:
            pL0 = float(params.get("PL0", 0.0))
            pT = float(params.get("Pt", 0.0))
            pG = float(params.get("Pg", 0.0))
            pS = float(params.get("Ps", 0.0))
        except (TypeError, ValueError):
            return []
        
        pL_before = pL0
        trace = []
        for i, o in enumerate(seq):
            pred_correct = pL_before * (1 - pS) + (1 - pL_before) * pG
            pL_after = pL_before + (1 - pL_before) * pT
            if o == 1:
                lik = (1 - pS) * pL_after + pG * (1 - pL_after)
                pL_after = ((1 - pS) * pL_after) / lik if lik > 1e-300 else pL_after
            else:
                lik = pS * pL_after + (1 - pG) * (1 - pL_after)
                pL_after = (pS * pL_after) / lik if lik > 1e-300 else pL_after
            trace.append({
                "step": i + 1,
                "correct": int(o),
                "before": round(float(pL_before), 6),
                "after": round(float(pL_after), 6),
                "pred_correct": round(float(pred_correct), 6),
            })
            pL_before = pL_after
        return trace

    @staticmethod
    def _prob_to_grade_simple(p: float) -> str:'''

content = content.replace(old_grade, new_grade)

with open(runner_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ grey_box_runner.py 已修改：')
print('  - 替换 bkt.predict HTTP 调用为本地纯计算')
print('  - 新增 _local_bkt_predict 静态方法')
print('  - 性能提升：从 N 次 HTTP 请求 → 0 次，纯本地计算')

# 验证语法
import py_compile
try:
    py_compile.compile(runner_path, doraise=True)
    print('✅ 语法验证通过')
except py_compile.PyCompileError as e:
    print('❌ 语法错误: %s' % e)
