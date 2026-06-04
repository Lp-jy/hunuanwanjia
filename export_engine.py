# -*- coding: utf-8 -*-
"""
导出引擎 — Excel / CSV / SPSS 格式导出
"""

import io
import csv
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from config import VARIABLES, COMPUTED_VARIABLES, get_variable_options


HEADER_FILL = PatternFill(start_color="2E86C1", end_color="2E86C1", fill_type="solid")
HEADER_FONT = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
CELL_FONT = Font(name="微软雅黑", size=10)
TITLE_FONT = Font(name="微软雅黑", size=14, bold=True)
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _safe_val(v):
    """将值转换为Excel安全的格式"""
    if pd.isna(v) or v is None:
        return ""
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return round(float(v), 2)
    if isinstance(v, np.bool_):
        return int(v)
    if hasattr(v, "strftime"):
        return v.strftime("%Y-%m-%d %H:%M")
    return v


def _get_ordered_columns(df):
    """按模块顺序排列列"""
    module_order = ["A", "B", "C", "D", "E", "F"]
    ordered = []
    # 元数据列
    for col in ["id", "timestamp", "community", "community_name", "investigator"]:
        if col in df.columns and col not in ordered:
            ordered.append(col)

    # 按模块排列
    for mod in module_order:
        mod_vars = sorted(
            [k for k in VARIABLES if VARIABLES[k]["module"] == mod],
            key=lambda x: (len(x), x)  # C1, C2, ..., C10, C11...
        )
        for var in mod_vars:
            if var in df.columns and var not in ordered:
                ordered.append(var)
        # 多选拆分列
        for col in sorted(df.columns):
            if col not in ordered and any(col.startswith(f"{var}_") for var in mod_vars):
                ordered.append(col)

    # 计算变量
    for var in COMPUTED_VARIABLES:
        if var in df.columns and var not in ordered:
            ordered.append(var)

    # 其他未排序的列
    for col in df.columns:
        if col not in ordered:
            ordered.append(col)

    return ordered


def _auto_width(ws):
    """自动调整列宽"""
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                # 中文字符算2个宽度
                val = str(cell.value)
                length = sum(2 if ord(c) > 127 else 1 for c in val)
                max_len = max(max_len, length)
        ws.column_dimensions[col_letter].width = min(max_len + 4, 40)


def export_excel(df):
    """
    导出Excel：双Sheet
    Sheet 1: 数据（原始 + 计算得分 + 值标签行）
    Sheet 2: 编码表（变量名、中文标签、值编码对应）
    """
    wb = Workbook()
    ws_data = wb.active
    ws_data.title = "调查数据"

    columns = _get_ordered_columns(df)

    # 第1行：变量名
    for col_idx, col_name in enumerate(columns, 1):
        cell = ws_data.cell(row=1, column=col_idx, value=col_name)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    # 第2行：中文标签
    for col_idx, col_name in enumerate(columns, 1):
        var_info = VARIABLES.get(col_name) or COMPUTED_VARIABLES.get(col_name, {})
        label = var_info.get("label", "")
        cell = ws_data.cell(row=2, column=col_idx, value=label)
        cell.font = Font(name="微软雅黑", size=9, color="555555")
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN_BORDER

    # 数据行
    for row_idx, (_, row) in enumerate(df.iterrows()):
        for col_idx, col_name in enumerate(columns):
            val = row.get(col_name)
            cell = ws_data.cell(row=row_idx + 3, column=col_idx + 1, value=_safe_val(val))
            cell.font = CELL_FONT
            cell.border = THIN_BORDER

    # 冻结窗格
    ws_data.freeze_panes = "A3"
    _auto_width(ws_data)

    # ---- Sheet 2: 编码表 ----
    ws_code = wb.create_sheet("编码表")
    ws_code.append(["变量名", "中文标签", "类型", "模块", "编码值", "值标签"])
    for col in ws_code[1]:
        col.font = HEADER_FONT
        col.fill = HEADER_FILL
        col.border = THIN_BORDER

    row_idx = 2
    for var_name in columns:
        var_info = VARIABLES.get(var_name) or COMPUTED_VARIABLES.get(var_name)
        if not var_info:
            continue
        var_label = var_info.get("label", "")
        var_type = var_info.get("type", "")
        var_module = var_info.get("module", "")
        options = get_variable_options(var_name)

        if options:
            for val, label in options.items():
                ws_code.cell(row=row_idx, column=1, value=var_name).border = THIN_BORDER
                ws_code.cell(row=row_idx, column=2, value=var_label).border = THIN_BORDER
                ws_code.cell(row=row_idx, column=3, value=var_type).border = THIN_BORDER
                ws_code.cell(row=row_idx, column=4, value=var_module).border = THIN_BORDER
                ws_code.cell(row=row_idx, column=5, value=val).border = THIN_BORDER
                ws_code.cell(row=row_idx, column=6, value=label).border = THIN_BORDER
                for c in range(1, 7):
                    ws_code.cell(row=row_idx, column=c).font = CELL_FONT
                row_idx += 1
        else:
            ws_code.cell(row=row_idx, column=1, value=var_name).border = THIN_BORDER
            ws_code.cell(row=row_idx, column=2, value=var_label).border = THIN_BORDER
            ws_code.cell(row=row_idx, column=3, value=var_type).border = THIN_BORDER
            ws_code.cell(row=row_idx, column=4, value=var_module).border = THIN_BORDER
            ws_code.cell(row=row_idx, column=5, value="-").border = THIN_BORDER
            ws_code.cell(row=row_idx, column=6, value="-").border = THIN_BORDER
            for c in range(1, 7):
                ws_code.cell(row=row_idx, column=c).font = CELL_FONT
            row_idx += 1

    _auto_width(ws_code)
    ws_code.freeze_panes = "A2"

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def export_csv(df):
    """导出CSV（UTF-8 BOM，兼容Excel）"""
    output = io.StringIO()
    output.write("﻿")  # BOM

    columns = _get_ordered_columns(df)
    writer = csv.writer(output)

    # 头行：变量名
    writer.writerow(columns)
    # 第二行：中文标签
    labels = []
    for col in columns:
        var_info = VARIABLES.get(col) or COMPUTED_VARIABLES.get(col, {})
        labels.append(var_info.get("label", col))
    writer.writerow(labels)

    # 数据行
    for _, row in df.iterrows():
        writer.writerow([_safe_val(row.get(col)) for col in columns])

    output.seek(0)
    bio = io.BytesIO()
    bio.write(output.getvalue().encode("utf-8-sig"))
    bio.seek(0)
    return bio


def export_spss(df):
    """
    导出SPSS就绪格式：数值编码的Excel文件
    - 变量名行
    - 变量标签行
    - 纯数值数据
    - 单独的值标签表
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "SPSS数据"

    # 只保留数值变量
    numeric_cols = []
    for col in _get_ordered_columns(df):
        if col in df.columns:
            series = df[col]
            if series.dtype in ("object", "string"):
                # 文本列，尝试保留
                numeric_cols.append(col)
            else:
                numeric_cols.append(col)

    # 变量名行
    for col_idx, col_name in enumerate(numeric_cols, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.border = THIN_BORDER

    # 变量标签行
    for col_idx, col_name in enumerate(numeric_cols, 1):
        var_info = VARIABLES.get(col_name) or COMPUTED_VARIABLES.get(col_name, {})
        label = var_info.get("label", col_name)
        cell = ws.cell(row=2, column=col_idx, value=label)
        cell.font = Font(name="微软雅黑", size=9, color="666666")
        cell.border = THIN_BORDER

    # 数据行（纯数值，便于SPSS读入）
    for row_idx, (_, row) in enumerate(df.iterrows()):
        for col_idx, col_name in enumerate(numeric_cols):
            val = row.get(col_name)
            if pd.isna(val) or val is None or val == "":
                val = ""
            elif isinstance(val, (np.integer, int)):
                val = int(val)
            elif isinstance(val, (np.floating, float)):
                val = round(float(val), 2)
            elif isinstance(val, np.bool_):
                val = int(val)
            cell = ws.cell(row=row_idx + 3, column=col_idx + 1, value=val)
            cell.font = CELL_FONT
            cell.border = THIN_BORDER

    ws.freeze_panes = "A3"

    # ---- SPSS值标签表 ----
    ws_labels = wb.create_sheet("SPSS值标签")
    ws_labels.append(["变量名", "编码值", "值标签"])
    for col in ws_labels[1]:
        col.font = HEADER_FONT
        col.fill = HEADER_FILL
        col.border = THIN_BORDER

    row_idx = 2
    for var_name in numeric_cols:
        options = get_variable_options(var_name)
        if options:
            for val, label in options.items():
                ws_labels.cell(row=row_idx, column=1, value=var_name).border = THIN_BORDER
                ws_labels.cell(row=row_idx, column=2, value=val).border = THIN_BORDER
                ws_labels.cell(row=row_idx, column=3, value=label).border = THIN_BORDER
                for c in range(1, 4):
                    ws_labels.cell(row=row_idx, column=c).font = CELL_FONT
                row_idx += 1

    _auto_width(ws_labels)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output
