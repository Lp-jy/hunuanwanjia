# -*- coding: utf-8 -*-
"""
数据模型 — 加载、清洗、规范化、计算变量引擎
支持从 HTML 问卷导出的 JSON 和 CSV 格式加载数据
"""

import json
import csv
import io
import re
import pandas as pd
import numpy as np
from datetime import datetime

from config import (
    VARIABLES, COMPUTED_VARIABLES, DIMENSION_ITEMS,
    get_all_likert_variables, get_module_variables
)


def normalize_key(key):
    """
    规范化变量名：处理 HTML 问卷中不一致的键名格式
    C_C1 → C1, E_E1 → E1, BARTHEL_B1 → B1, D8_D8_1 → D8_1
    """
    key = key.strip()
    # D8_D8_1 → D8_1
    if key.startswith("D8_D8_"):
        key = key.replace("D8_D8_", "D8_", 1)
    # C_C1 → C1, E_E1 → E1
    for prefix in ["C_C", "E_E"]:
        if key.startswith(prefix):
            key = key.replace(prefix, prefix[0], 1)
    # BARTHEL_B → B
    if key.startswith("BARTHEL_B"):
        key = key.replace("BARTHEL_B", "B", 1)
    # F2_0..F2_5 → F2_1..F2_6 (0-index → 1-index)
    m = re.match(r"^F2_(\d)$", key)
    if m:
        idx = int(m.group(1)) + 1
        key = f"F2_{idx}"
    return key


def parse_checkbox_value(value, n_options):
    """将多选字符串转为 one-hot 字典"""
    result = {}
    if isinstance(value, (int, float)) and not pd.isna(value):
        value = str(int(value))
    if isinstance(value, str) and value.strip():
        parts = [p.strip() for p in value.replace("，", ",").split(",")]
        for i in range(1, n_options + 1):
            result[str(i)] = 1 if (str(i) in parts or str(float(i)) in parts) else 0
    else:
        for i in range(1, n_options + 1):
            result[str(i)] = 0
    return result


def parse_datetime(val):
    """尝试将值解析为日期时间"""
    if pd.isna(val) or val is None:
        return None
    if isinstance(val, (datetime, pd.Timestamp)):
        return val
    try:
        return pd.to_datetime(str(val))
    except Exception:
        return None


def load_json_data(file_content):
    """
    加载 HTML 问卷导出的 JSON 数据
    支持单个对象或数组格式
    """
    data = json.loads(file_content)
    if isinstance(data, dict):
        data = [data]
    return data


def load_csv_data(file_content):
    """加载 CSV 数据"""
    df = pd.read_csv(io.StringIO(file_content))
    return df.to_dict("records")


def normalize_records(records):
    """
    规范化所有记录：统一键名、拆分多选、转换类型
    返回 (normalized_records, warnings)
    """
    warnings = []
    normalized = []

    # 预定义需要拆分的多选变量及其选项数
    checkbox_vars = {
        "A9": 6, "A16": 11, "D2": 8, "D4": 7, "D5": 6, "F3": 8,
    }

    for i, record in enumerate(records):
        row = {}
        for key, value in record.items():
            nkey = normalize_key(key)

            # 处理多选变量
            if nkey in checkbox_vars:
                parsed = parse_checkbox_value(value, checkbox_vars[nkey])
                for opt, val in parsed.items():
                    row[f"{nkey}_{opt}"] = val
                continue

            # 处理已知变量：转数值
            if nkey in VARIABLES:
                vtype = VARIABLES[nkey]["type"]
                if vtype in ("radio", "likert5", "likert4", "barthel"):
                    try:
                        row[nkey] = int(float(value)) if value not in (None, "", "null", "undefined") else np.nan
                    except (ValueError, TypeError):
                        row[nkey] = np.nan
                elif vtype == "number":
                    try:
                        row[nkey] = float(value) if value not in (None, "", "null", "undefined") else np.nan
                    except (ValueError, TypeError):
                        row[nkey] = np.nan
                else:
                    row[nkey] = str(value) if value not in (None, np.nan) else ""
            else:
                # 未知变量：保留原值
                row[nkey] = value

        # 添加元数据
        if "id" not in row:
            row["id"] = i + 1
        normalized.append(row)

    return normalized, warnings


def to_dataframe(records):
    """将规范化记录列表转为 pandas DataFrame"""
    df = pd.DataFrame(records)
    # 确保所有 VARIABLES 中的列都存在
    for var_name in VARIABLES:
        if var_name not in df.columns:
            df[var_name] = np.nan
    # 解析时间戳
    if "timestamp" in df.columns:
        df["timestamp"] = df["timestamp"].apply(parse_datetime)
    elif "submit_time" in df.columns:
        df["timestamp"] = df["submit_time"].apply(parse_datetime)
    else:
        df["timestamp"] = pd.NaT
    return df


def compute_scores(df):
    """
    计算所有衍生变量：维度得分、ADL总分、年龄分组等
    返回带计算列的 DataFrame
    """
    df = df.copy()

    # --- 模块B：ADL总分和等级 ---
    b_cols = [f"B{i}" for i in range(1, 11)]
    available_b = [c for c in b_cols if c in df.columns]
    if available_b:
        df["B_Total"] = df[available_b].sum(axis=1, min_count=1)
        df["B_Total"] = df["B_Total"].clip(0, 100)

        def adl_grade(score):
            if pd.isna(score):
                return np.nan
            if score == 100:
                return 1
            elif score >= 61:
                return 2
            elif score >= 41:
                return 3
            else:
                return 4

        df["ADL_Grade"] = df["B_Total"].apply(adl_grade)

    # --- 模块C：维度得分 ---
    for dim_key, dim_info in DIMENSION_ITEMS.items():
        items = dim_info["items"]
        min_valid = dim_info["min_valid"]
        available_items = [i for i in items if i in df.columns]
        if len(available_items) >= min_valid:
            score_col = {"dim1": "Dim1_Score", "dim2": "Dim2_Score", "dim3": "Dim3_Score"}[dim_key]
            valid_count = df[available_items].notna().sum(axis=1)
            df[score_col] = np.where(
                valid_count >= min_valid,
                df[available_items].mean(axis=1),
                np.nan,
            )

    # --- 总需求得分 ---
    c_cols = [f"C{i}" for i in range(1, 23)]
    available_c = [c for c in c_cols if c in df.columns]
    if len(available_c) >= 15:
        valid_c = df[available_c].notna().sum(axis=1)
        df["Total_Score"] = np.where(
            valid_c >= 15,
            df[available_c].mean(axis=1),
            np.nan,
        )

    # --- 慢性病数量（从A16多选计算）---
    a16_cols = [f"A16_{i}" for i in range(1, 11)]  # A16_1..A16_10（排除A16_11"无慢性病"）
    available_a16 = [c for c in a16_cols if c in df.columns]
    if available_a16:
        # 如果有无慢性病变量的第11项且选了它，数量=0
        if "A16_11" in df.columns:
            df["A17"] = np.where(
                df["A16_11"] == 1, 0,
                df[available_a16].sum(axis=1)
            )
        else:
            df["A17"] = df[available_a16].sum(axis=1)
        df["A17"] = df["A17"].astype(int)

    # --- 年龄分组 ---
    if "A1" in df.columns:
        def age_group(age):
            if pd.isna(age):
                return np.nan
            age = int(age)
            if age < 70:
                return 1
            elif age < 80:
                return 2
            elif age < 90:
                return 3
            else:
                return 4

        df["Age_Group"] = df["A1"].apply(age_group)

    # --- 需求水平（二分类）---
    if "Total_Score" in df.columns:
        median_val = df["Total_Score"].median()
        if not pd.isna(median_val):
            df["Need_High"] = (df["Total_Score"] >= median_val).astype(int)
            df["_Need_Median"] = median_val  # 存储中位数供前端显示

    # --- 空巢/独居 ---
    if "A5" in df.columns:
        df["EmptyNest"] = df["A5"].apply(
            lambda x: 1 if x in (3, 4) else (0 if pd.notna(x) else np.nan)
        )

    # --- 多种慢性病 ---
    if "A17" in df.columns:
        df["MultiChronic"] = (df["A17"] >= 2).astype(int)

    # --- 慢性病数量分组 ---
    if "A17" in df.columns:
        def chronic_group(n):
            if pd.isna(n):
                return np.nan
            n = int(n)
            if n >= 3:
                return 3
            return n

        df["ChronicGroup"] = df["A17"].apply(chronic_group)

    # --- 完成率（各受访者的模块完成率）---
    modules = {"A": 18, "B": 10, "C": 22, "D": 10, "E": 8, "F": 5}
    for mod, expected_count in modules.items():
        mod_cols = [k for k in VARIABLES if VARIABLES[k]["module"] == mod and VARIABLES[k]["type"] not in ("text", "computed")]
        available_mod = [c for c in mod_cols if c in df.columns]
        if available_mod:
            df[f"completion_{mod}"] = df[available_mod].notna().sum(axis=1) / len(available_mod)

    return df


def load_data(file_content, file_type="json"):
    """
    主入口：加载数据 → 规范化 → 转DataFrame → 计算得分
    自动检测问卷星CSV格式并映射为标准变量名
    返回 (df, metadata, warnings)
    """
    warnings = []

    # 加载
    if file_type == "json":
        records = load_json_data(file_content)
    elif file_type == "csv":
        records = load_csv_data(file_content)
    else:
        # 自动检测
        try:
            records = load_json_data(file_content)
            file_type = "json"
        except (json.JSONDecodeError, ValueError):
            records = load_csv_data(file_content)
            file_type = "csv"

    # 如果是CSV格式，尝试检测问卷星格式并映射
    wjx_report = None
    if file_type == "csv" and len(records) > 0:
        try:
            from wjx_adapter import detect_wjx_format, map_wjx_to_standard
            # 重新用pandas读取
            df_raw = pd.read_csv(io.StringIO(file_content))
            if detect_wjx_format(df_raw.columns):
                df_mapped, wjx_report = map_wjx_to_standard(df_raw)
                # 转回records进行后续处理
                df_mapped = df_mapped.where(pd.notna(df_mapped), None)
                records = df_mapped.to_dict("records")
                warnings.append(f"检测到问卷星CSV格式，已自动映射{wjx_report['mapped_columns']}个列")
                if wjx_report['skipped_columns'] > 0:
                    warnings.append(f"跳过了{wjx_report['skipped_columns']}个无关列")
        except Exception as e:
            warnings.append(f"问卷星适配器未启用: {str(e)}")

    # 规范化
    records, norm_warnings = normalize_records(records)
    warnings.extend(norm_warnings)

    # 转DataFrame
    df = to_dataframe(records)

    # 计算得分
    df = compute_scores(df)

    # 元数据
    metadata = {
        "n_records": len(df),
        "n_columns": len(df.columns),
        "file_type": file_type,
        "columns": list(df.columns),
        "warnings": warnings,
    }

    return df, metadata, warnings
