# -*- coding: utf-8 -*-
"""学校阅卷系统 Excel 适配插件入口"""
import base64
import io

from . import vendors
from . import scoremap


class VendorExcel:
    """阅卷表 Excel 适配器"""

    def __init__(self, registry, host_addon):
        self.registry = registry
        self.host_addon = host_addon
        self.namespace = "pbp.plugins.paw.vendor_excel"

    def on_load(self):
        self.registry.register(self.namespace, "parse_table", self.parse_table)
        self.registry.register(self.namespace, "auto_detect_vendor", self.auto_detect_vendor)
        print("[Vendor-Excel] 阅卷表 Excel 插件已加载（管线 v0.1）")

    def on_unload(self):
        self.registry.unregister_namespace(self.namespace)

    def auto_detect_vendor(self, headers):
        """自动识别厂商类型"""
        vendor = vendors.detect_vendor(headers)
        preset = vendors.get_vendor_preset(vendor)
        return {
            "ok": True,
            "vendor": vendor,
            "preset": preset
        }

    def parse_table(self, file_b64, filename, column_map, score_rule):
        """
        解析阅卷系统导出表
        完整管线：解码 → 读取表头 → 厂商识别 → 列映射 → 宽表转长表 → 分数换算
        """
        try:
            # 1. 尝试用 pandas 读取
            import pandas as pd
        except ImportError:
            return {"ok": False, "error": "需要安装 pandas 和 openpyxl"}

        try:
            # 2. 解码 base64 文件
            file_data = base64.b64decode(file_b64)

            # 3. 读取 Excel
            df = pd.read_excel(io.BytesIO(file_data))
            headers = list(df.columns)

            # 4. 自动识别厂商（如果 column_map 为空）
            if not column_map or column_map.get("auto_detect"):
                vendor_info = self.auto_detect_vendor(headers)
                vendor = vendor_info["vendor"]
                preset = vendor_info["preset"]

                # 用预设补全 column_map
                if not column_map.get("student_id"):
                    column_map["student_id"] = preset.get("student_id_col")
                if not column_map.get("name"):
                    column_map["name"] = preset.get("name_col")
                column_map["vendor"] = vendor

            # 5. 列映射
            mapping = vendors.map_columns(headers, column_map)

            # 6. 宽表转长表
            data_rows = df.values.tolist()
            normalized_rows = scoremap.normalize_columns_to_rows(headers, data_rows, mapping)

            # 7. 分数换算
            converted = scoremap.apply_scoremap(normalized_rows, score_rule or {})

            return {
                "ok": True,
                "vendor": column_map.get("vendor", "unknown"),
                "total_students": len(set(r["student_id"] for r in converted)),
                "total_records": len(converted),
                "records": converted
            }

        except Exception as e:
            return {"ok": False, "error": f"Excel 解析失败: {str(e)}"}
