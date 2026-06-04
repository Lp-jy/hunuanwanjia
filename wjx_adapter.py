# -*- coding: utf-8 -*-
"""
问卷星 CSV 导出 → 标准变量名 自动映射适配器

问卷星导出的CSV列名是中文题目文本（如"A2. 性别"），
此模块将其映射为 data_model 期望的标准变量名（如 A2）。

映射规则：
  1. 题目编号匹配（A1-A18, B1-B10, C1-C22, D1-D10, E1-E8, F1-F5）
  2. 矩阵题自动展开（C模块、E模块、F2满意度矩阵、D8小程序矩阵）
  3. 多选题自动拆分（A9, A16, D2, D4, D5, F3）
  4. Barthel ADL自动识别
"""

import re
import pandas as pd
import numpy as np


# ============================================================
# 映射规则定义
# ============================================================

# 问卷星多选列名 → 标准变量
# 问卷星多选题导出时每个选项一列，列名包含选项文本
CHECKBOX_PATTERNS = {
    "A9": [
        ("养老金", "A9_1"), ("退休金", "A9_1"),
        ("子女赡养", "A9_2"),
        ("储蓄", "A9_3"), ("投资", "A9_3"),
        ("政府补贴", "A9_4"), ("低保", "A9_4"),
        ("仍在工作", "A9_5"),
        ("其他", None),  # 标记，后面处理
    ],
    "A16": [
        ("高血压", "A16_1"), ("糖尿病", "A16_2"), ("冠心病", "A16_3"),
        ("脑卒中", "A16_4"), ("中风", "A16_4"),
        ("慢性阻塞性肺病", "A16_5"), ("COPD", "A16_5"),
        ("关节炎", "A16_6"), ("风湿", "A16_6"),
        ("骨质疏松", "A16_7"),
        ("白内障", "A16_8"), ("青光眼", "A16_8"),
        ("肿瘤", "A16_9"),
        ("无慢性病", "A16_11"),
    ],
    "D2": [
        ("专业能力", "D2_1"), ("能力不足", "D2_1"),
        ("持续性", "D2_2"), ("持续性差", "D2_2"),
        ("收费", "D2_3"), ("收费太高", "D2_3"),
        ("安全", "D2_4"),
        ("不信任", "D2_5"),
        ("家里人不放心", "D2_6"), ("家人不放心", "D2_6"),
        ("没必要", "D2_7"),
    ],
    "D4": [
        ("离家近", "D4_1"), ("方便", "D4_1"),
        ("环境熟悉", "D4_2"), ("安全感", "D4_2"),
        ("同龄人", "D4_3"), ("交流", "D4_3"),
        ("费用", "D4_4"), ("费用比上门低", "D4_4"),
        ("社区工作人员在场", "D4_5"), ("更放心", "D4_5"),
        ("时间固定", "D4_6"), ("可预期", "D4_6"),
    ],
    "D5": [
        ("不用出门", "D5_1"), ("省体力", "D5_1"),
        ("更自在", "D5_2"), ("舒服", "D5_2"),
        ("隐私", "D5_3"), ("隐私性", "D5_3"),
        ("时间更灵活", "D5_4"), ("灵活", "D5_4"),
        ("居家环境", "D5_5"), ("针对性建议", "D5_5"),
    ],
    "F3": [
        ("操作不专业", "F3_1"), ("不专业", "F3_1"),
        ("缺乏医疗知识", "F3_2"), ("医疗知识", "F3_2"),
        ("费用太高", "F3_3"),
        ("流动性大", "F3_4"), ("不稳定", "F3_4"),
        ("态度不好", "F3_5"), ("服务态度", "F3_5"),
        ("没保障", "F3_6"), ("出了问题", "F3_6"),
        ("没遇到问题", "F3_7"),
        ("未使用过家政", "F3_8"),
    ],
}

# 元数据列（问卷星自动生成的，非问卷内容列）
META_COLUMNS_PATTERNS = [
    "序号", "编号", "提交答卷时间", "所用时间", "来源", "来源详情",
    "来自IP", "ID", "id",
]


def detect_wjx_format(columns):
    """检测是否为问卷星CSV导出格式"""
    # 问卷星CSV的列名通常是中文题目文本
    chinese_cols = [c for c in columns if any('一' <= ch <= '鿿' for ch in str(c))]
    return len(chinese_cols) > len(columns) * 0.3


def is_meta_column(col_name):
    """判断是否为问卷星元数据列"""
    col_str = str(col_name).strip()
    for pattern in META_COLUMNS_PATTERNS:
        if pattern in col_str:
            return True
    return False


def extract_var_code(col_name):
    """
    从列名中提取标准变量编号
    例: "A2. 性别" → "A2"
         "C1.血压测量、血糖检测等常规生命体征监测" → "C1"
         "BARTHEL_B1" → "B1"
    """
    col_str = str(col_name).strip()

    # 直接匹配标准格式: A2, C1, D8_1, E_E1 等
    m = re.match(r'^([A-F]\d+(?:_\d+)?)', col_str)
    if m:
        code = m.group(1)
        # 处理 E_E1 → E1
        if re.match(r'^([EF])_\1(\d+)', code):
            code = re.sub(r'^([EF])_\1', r'\1', code)
        return code

    # C_C1 → C1
    m = re.match(r'^C_C(\d+)', col_str)
    if m:
        return f"C{m.group(1)}"

    # E_E1 → E1
    m = re.match(r'^E_E(\d+)', col_str)
    if m:
        return f"E{m.group(1)}"

    # 搜索题目编号: A1-A18, B1-B10, C1-C22, D1-D10, E1-E8, F1-F5
    m = re.search(r'\b([A-F])(\d+)\b', col_str)
    if m:
        return f"{m.group(1)}{m.group(2)}"

    # D8.x 或 D8_x
    m = re.search(r'D8[._](\d)', col_str)
    if m:
        return f"D8_{m.group(1)}"

    # F2.x 或 F2_x
    m = re.search(r'F2[._](\d)', col_str)
    if m:
        return f"F2_{int(m.group(1))+1}"

    return None


def map_wjx_to_standard(df):
    """
    将问卷星导出的 DataFrame 映射为标准变量名
    返回 (mapped_df, mapping_report)
    """
    mapping = {}
    skipped = []
    checkbox_extra = {}  # 多选的额外列

    for col in df.columns:
        if is_meta_column(col):
            if "提交答卷时间" in str(col):
                mapping[col] = "timestamp"
            elif "序号" in str(col) or "编号" in str(col):
                mapping[col] = "id"
            else:
                skipped.append(col)
            continue

        code = extract_var_code(col)
        if code:
            mapping[col] = code
        else:
            # 尝试匹配多选或特殊题型
            matched = False
            for var_prefix, patterns in CHECKBOX_PATTERNS.items():
                for keyword, target in patterns:
                    if keyword in str(col):
                        if target:
                            checkbox_extra[col] = target
                        matched = True
                        break
                if matched:
                    break

            if not matched:
                skipped.append(col)

    # 重命名列
    df_mapped = df.rename(columns=mapping)

    # 处理多选拆分列
    for orig_col, target_col in checkbox_extra.items():
        if orig_col not in df_mapped.columns:
            continue
        # 将多选列的值（通常是文本或数字1）转换为1/0
        df_mapped[target_col] = df_mapped[orig_col].apply(
            lambda x: 1 if (pd.notna(x) and str(x).strip() not in ("", "0", "否", "未选中")) else 0
        )
        if orig_col not in mapping.values():
            df_mapped = df_mapped.drop(columns=[orig_col], errors="ignore")

    # 删除跳过的无关列
    for col in skipped:
        if col in df_mapped.columns:
            df_mapped = df_mapped.drop(columns=[col], errors="ignore")

    # 数值类型转换
    from config import VARIABLES
    for col in df_mapped.columns:
        if col in VARIABLES:
            vtype = VARIABLES[col]["type"]
            if vtype in ("radio", "likert5", "likert4", "barthel"):
                df_mapped[col] = pd.to_numeric(df_mapped[col], errors="coerce")
            elif vtype == "number":
                df_mapped[col] = pd.to_numeric(df_mapped[col], errors="coerce")

    # 处理A9多选题（如果问卷星导出了A9列的逗号分隔文本）
    if "A9" in df_mapped.columns and not any(c.startswith("A9_") for c in df_mapped.columns):
        # A9可能是一个逗号分隔的文本列，需要拆分
        pass  # 暂时保留原值，data_model会处理

    report = {
        "mapped_columns": len(mapping),
        "skipped_columns": len(skipped),
        "checkbox_extra_columns": len(checkbox_extra),
        "total_original_columns": len(df.columns),
        "mapping": {str(k): str(v) for k, v in mapping.items()},
        "skipped": [str(c) for c in skipped],
    }

    return df_mapped, report
