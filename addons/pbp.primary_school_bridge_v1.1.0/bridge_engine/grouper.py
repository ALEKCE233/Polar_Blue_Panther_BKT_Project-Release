# -*- coding: utf-8 -*-
"""2.2.4 分组策略基础协议"""


class Grouper:
    """默认策略：按掌握概率均匀分组（组内混合高/中/低）"""

    def group(self, students, group_size=4):
        if not students:
            return []
        # students: [{"id":..., "prob":...}, ...]
        sorted_students = sorted(students, key=lambda s: s.get("prob", 0))
        groups = []
        current = []
        # 蛇形分组：从低到高再从高到低，确保每组混合水平
        low_first = sorted_students[:len(sorted_students)//2]
        high_first = sorted_students[len(sorted_students)//2:][::-1]
        mixed = []
        for i in range(max(len(low_first), len(high_first))):
            if i < len(low_first):
                mixed.append(low_first[i])
            if i < len(high_first):
                mixed.append(high_first[i])
        for s in mixed:
            current.append(s)
            if len(current) >= group_size:
                groups.append(current)
                current = []
        if current:
            groups.append(current)
        return groups
