# -*- coding: utf-8 -*-
"""
分析引擎 — 频率分析、描述统计、交叉分析
"""

import numpy as np
import pandas as pd
from config import (
    VARIABLES, COMPUTED_VARIABLES, DIMENSION_ITEMS,
    get_variable_options, get_all_likert_variables, get_module_variables,
)


def _safe_int(v):
    """安全转整数"""
    try:
        if pd.isna(v) or v is None:
            return None
        return int(float(v))
    except (ValueError, TypeError):
        return None


def get_overview_summary(df):
    """总览统计"""
    n_total = len(df)
    # 有效问卷 = 核心变量完成率 >= 70%
    core_vars = [f"C{i}" for i in range(1, 23)] + ["A2", "A18", "D3"]
    available_core = [c for c in core_vars if c in df.columns]
    if available_core:
        completion = df[available_core].notna().mean(axis=1)
        valid_mask = completion >= 0.7
        n_valid = valid_mask.sum()
        n_invalid = n_total - n_valid
    else:
        n_valid = n_total
        n_invalid = 0

    # 日期范围
    date_range = ""
    if "timestamp" in df.columns:
        timestamps = df["timestamp"].dropna()
        if len(timestamps) > 0:
            dmin = timestamps.min()
            dmax = timestamps.max()
            if hasattr(dmin, "strftime"):
                date_range = f"{dmin.strftime('%Y-%m-%d')} 至 {dmax.strftime('%Y-%m-%d')}"
            else:
                date_range = f"{str(dmin)[:10]} 至 {str(dmax)[:10]}"

    # 社区数量
    n_communities = 0
    if "community" in df.columns:
        n_communities = df["community"].nunique()
    elif "community_name" in df.columns:
        n_communities = df["community_name"].nunique()

    # 各模块完成率
    module_completion = {}
    for mod, mod_label in [("A", "一般资料"), ("B", "ADL"), ("C", "护理需求"), ("D", "服务偏好"), ("E", "障碍因素"), ("F", "满意度")]:
        mod_vars = [k for k in VARIABLES if VARIABLES[k]["module"] == mod and VARIABLES[k]["type"] not in ("text", "computed")]
        available = [c for c in mod_vars if c in df.columns]
        if available:
            rate = df[available].notna().all(axis=1).mean()
            module_completion[mod] = round(float(rate * 100), 1)

    return {
        "n_total": int(n_total),
        "n_valid": int(n_valid),
        "n_invalid": int(n_invalid),
        "completion_rate": round(float(n_valid / n_total * 100), 1) if n_total > 0 else 0,
        "date_range": date_range,
        "n_communities": int(n_communities) if n_communities else None,
        "module_completion": module_completion,
    }


def get_overview_timeline(df):
    """提交时间线"""
    if "timestamp" not in df.columns or df["timestamp"].isna().all():
        return []

    ts = df["timestamp"].dropna()
    if len(ts) == 0:
        return []

    # 按天聚合
    dates = ts.dt.date if hasattr(ts, "dt") else ts
    timeline = pd.Series(dates).value_counts().sort_index()
    return [{"date": str(d), "count": int(c)} for d, c in timeline.items()]


def get_frequency(df, variable):
    """单变量频率分布"""
    var_info = VARIABLES.get(variable) or COMPUTED_VARIABLES.get(variable, {})
    var_label = var_info.get("label", variable)
    var_type = var_info.get("type", "unknown")
    options = get_variable_options(variable)

    if variable not in df.columns:
        return {
            "variable": variable,
            "label": var_label,
            "type": var_type,
            "total_n": len(df),
            "valid_n": 0,
            "missing_n": len(df),
            "error": f"变量 {variable} 不在数据中",
            "frequencies": [],
        }

    series = df[variable].copy()

    if var_type in ("radio", "barthel", "likert5", "likert4", "computed"):
        # 分类变量
        valid = series.dropna()
        total_n = len(series)
        valid_n = len(valid)

        freqs = []
        if options:
            for val, label in options.items():
                count = int((valid == val).sum())
                freqs.append({
                    "value": val,
                    "label": label,
                    "count": count,
                    "percentage": round(count / valid_n * 100, 1) if valid_n > 0 else 0,
                })
        else:
            # 连续变量：分箱
            counts = valid.value_counts().sort_index()
            for val, count in counts.items():
                freqs.append({
                    "value": _safe_int(val) if _safe_int(val) is not None else val,
                    "label": str(_safe_int(val)) if _safe_int(val) is not None else str(val),
                    "count": int(count),
                    "percentage": round(int(count) / valid_n * 100, 1) if valid_n > 0 else 0,
                })

        return {
            "variable": variable,
            "label": var_label,
            "type": var_type,
            "total_n": total_n,
            "valid_n": valid_n,
            "missing_n": total_n - valid_n,
            "frequencies": freqs,
        }

    elif var_type == "checkbox":
        # 多选：查找所有拆分的列 (variable_1, variable_2, ...)
        checkbox_cols = sorted([c for c in df.columns if c.startswith(f"{variable}_") and c[len(variable)+1:].isdigit()])
        total_n = len(df)

        freqs = []
        for col in checkbox_cols:
            idx = int(col.split("_")[-1])
            label = options.get(idx, f"选项{idx}")
            count = int(df[col].fillna(0).astype(int).sum())
            freqs.append({
                "value": idx,
                "label": label,
                "count": count,
                "percentage": round(count / total_n * 100, 1) if total_n > 0 else 0,
            })

        return {
            "variable": variable,
            "label": var_label,
            "type": var_type,
            "total_n": total_n,
            "valid_n": total_n,
            "missing_n": 0,
            "frequencies": freqs,
        }

    elif var_type == "text":
        valid = series.dropna()
        return {
            "variable": variable,
            "label": var_label,
            "type": var_type,
            "total_n": len(series),
            "valid_n": len(valid),
            "missing_n": len(series) - len(valid),
            "text_responses": [str(v) for v in valid if str(v).strip()],
        }

    else:
        # number / computed
        valid = series.dropna()
        return {
            "variable": variable,
            "label": var_label,
            "type": var_type,
            "total_n": len(series),
            "valid_n": len(valid),
            "missing_n": len(series) - len(valid),
            "descriptive": {
                "mean": round(float(valid.mean()), 2) if len(valid) > 0 else None,
                "std": round(float(valid.std()), 2) if len(valid) > 0 else None,
                "median": round(float(valid.median()), 2) if len(valid) > 0 else None,
                "min": round(float(valid.min()), 2) if len(valid) > 0 else None,
                "max": round(float(valid.max()), 2) if len(valid) > 0 else None,
            },
        }


def get_module_frequencies(df, module):
    """获取模块内所有变量的频率"""
    variables = get_module_variables(module)
    # 只取非文本、非计算变量
    variables = [v for v in variables if VARIABLES[v]["type"] not in ("text", "computed")]
    results = {}
    for var in variables:
        if var in df.columns:
            results[var] = get_frequency(df, var)
    return results


def get_descriptive_stats(df):
    """Likert条目描述统计"""
    likert_vars = get_all_likert_variables()
    valid_vars = [v for v in likert_vars if v in df.columns]

    stats = []
    for var in valid_vars:
        series = df[var].dropna()
        if len(series) == 0:
            continue
        var_info = VARIABLES.get(var, {})
        stats.append({
            "variable": var,
            "label": var_info.get("label", var),
            "mean": round(float(series.mean()), 2),
            "std": round(float(series.std()), 2),
            "median": round(float(series.median()), 2),
            "min": int(series.min()),
            "max": int(series.max()),
            "n": int(len(series)),
            "module": var_info.get("module", ""),
            "dimension": var_info.get("dimension", ""),
            "dim_label": var_info.get("dim_label", ""),
        })

    # 按均值降序排列
    stats.sort(key=lambda x: x["mean"], reverse=True)
    return stats


def get_dimension_stats(df):
    """维度得分统计"""
    dim_scores = {}

    for dim_key, dim_info in DIMENSION_ITEMS.items():
        score_col = {"dim1": "Dim1_Score", "dim2": "Dim2_Score", "dim3": "Dim3_Score"}[dim_key]
        if score_col in df.columns:
            series = df[score_col].dropna()
            if len(series) > 0:
                dim_scores[dim_key] = {
                    "label": dim_info["label"],
                    "mean": round(float(series.mean()), 2),
                    "std": round(float(series.std()), 2),
                    "median": round(float(series.median()), 2),
                    "min": round(float(series.min()), 2),
                    "max": round(float(series.max()), 2),
                    "n": int(len(series)),
                }

    # 总需求得分
    if "Total_Score" in df.columns:
        series = df["Total_Score"].dropna()
        if len(series) > 0:
            dim_scores["total"] = {
                "label": "护理需求总均分",
                "mean": round(float(series.mean()), 2),
                "std": round(float(series.std()), 2),
                "median": round(float(series.median()), 2),
                "min": round(float(series.min()), 2),
                "max": round(float(series.max()), 2),
                "n": int(len(series)),
            }

    return dim_scores


def get_adl_stats(df):
    """ADL统计"""
    result = {}

    if "B_Total" in df.columns:
        series = df["B_Total"].dropna()
        if len(series) > 0:
            # 直方图分箱
            bins = [0, 40, 60, 99, 100]
            labels = ["≤40分(重度依赖)", "41-60分(中度依赖)", "61-99分(轻度依赖)", "100分(完全自理)"]
            hist_data = []
            for i in range(len(bins) - 1):
                if i < len(bins) - 2:
                    count = int(((series >= bins[i]) & (series < bins[i+1])).sum())
                else:
                    count = int(((series >= bins[i]) & (series <= bins[i+1])).sum())
                hist_data.append({"range": labels[i], "count": count})

            result["b_total"] = {
                "mean": round(float(series.mean()), 2),
                "std": round(float(series.std()), 2),
                "median": round(float(series.median()), 2),
                "min": int(series.min()),
                "max": int(series.max()),
                "n": int(len(series)),
                "histogram": hist_data,
            }

    if "ADL_Grade" in df.columns:
        result["adl_grade"] = get_frequency(df, "ADL_Grade")

    return result


def compute_crosstab(df, row_var, col_var):
    """
    交叉分析 — 两个分类变量的交叉表
    包含卡方检验（如果适用）
    """
    # 获取变量信息
    row_info = VARIABLES.get(row_var) or COMPUTED_VARIABLES.get(row_var, {})
    col_info = VARIABLES.get(col_var) or COMPUTED_VARIABLES.get(col_var, {})

    row_label = row_info.get("label", row_var)
    col_label = col_info.get("label", col_var)

    # 只保留有效数据
    subset = df[[row_var, col_var]].dropna().copy()
    if len(subset) == 0:
        return {"error": "无有效数据", "row_var": row_var, "col_var": col_var}

    # 转换为类别（含标签）
    row_opts = get_variable_options(row_var)
    col_opts = get_variable_options(col_var)

    subset["_row_cat"] = subset[row_var].apply(lambda x: _safe_int(x))
    subset["_col_cat"] = subset[col_var].apply(lambda x: _safe_int(x))

    # 交叉表计数
    ct = pd.crosstab(subset["_row_cat"], subset["_col_cat"])
    n = int(len(subset))

    # 构建表格
    table = []
    for row_val, row_name in (row_opts.items() if row_opts else {}):
        for col_val, col_name in (col_opts.items() if col_opts else {}):
            count = 0
            if row_val in ct.index and col_val in ct.columns:
                count = int(ct.loc[row_val, col_val])
            elif row_val in ct.index:
                count = 0
            elif col_val in ct.columns:
                count = 0

            row_total = int(ct.loc[row_val].sum()) if row_val in ct.index else 0
            col_total = int(ct[col_val].sum()) if col_val in ct.columns else 0

            table.append({
                "row": str(row_name),
                "row_val": row_val,
                "col": str(col_name),
                "col_val": col_val,
                "count": count,
                "row_pct": round(count / row_total * 100, 1) if row_total > 0 else 0,
                "col_pct": round(count / col_total * 100, 1) if col_total > 0 else 0,
            })

    # 卡方检验（简单版，仅当两个变量都有至少2个类别时）
    chi_square = None
    try:
        if ct.shape[0] >= 2 and ct.shape[1] >= 2:
            from scipy.stats import chi2_contingency
            chi2, p, dof, expected = chi2_contingency(ct.values)
            chi_square = {
                "statistic": round(float(chi2), 3),
                "p_value": round(float(p), 4),
                "dof": int(dof),
                "significant": p < 0.05,
            }
    except ImportError:
        pass
    except Exception:
        pass

    return {
        "row_var": row_var,
        "row_label": row_label,
        "col_var": col_var,
        "col_label": col_label,
        "table": table,
        "chi_square": chi_square,
        "n": n,
    }


def get_response_list(df, page=1, page_size=20):
    """分页响应列表"""
    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size

    # 摘要信息：id, 年龄, 性别, 社区, 日期
    summary_cols = []
    for col in ["id", "A1", "A2", "A18", "timestamp"]:
        if col in df.columns:
            summary_cols.append(col)

    page_df = df.iloc[start:end]

    responses = []
    for _, row in page_df.iterrows():
        item = {"idx": int(row.name) if hasattr(row, "name") else None}
        for col in summary_cols:
            val = row.get(col)
            if col == "A2" and "A2" in VARIABLES:
                opts = VARIABLES["A2"]["options"]
                val = opts.get(_safe_int(val), str(val))
            elif col == "A18" and "A18" in VARIABLES:
                opts = VARIABLES["A18"]["options"]
                val = opts.get(_safe_int(val), str(val))
            if pd.isna(val):
                val = None
            elif isinstance(val, (np.integer,)):
                val = int(val)
            elif isinstance(val, (np.floating,)):
                val = round(float(val), 2)
            elif hasattr(val, "strftime"):
                val = val.strftime("%Y-%m-%d %H:%M")
            item[col] = val
        responses.append(item)

    return {
        "responses": responses,
        "total": int(total),
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
    }


def get_response_detail(df, resp_id):
    """获取单条完整答卷"""
    try:
        resp_id = int(resp_id)
    except ValueError:
        pass

    # 按id列或索引查找
    if "id" in df.columns:
        match = df[df["id"] == resp_id]
    else:
        match = df.iloc[[resp_id]] if resp_id < len(df) else pd.DataFrame()

    if len(match) == 0:
        return None

    row = match.iloc[0]
    detail = {}

    # 按模块组织
    for mod, mod_label in [("A", "一般资料"), ("B", "ADL"), ("C", "护理需求"), ("D", "服务偏好"), ("E", "障碍因素"), ("F", "满意度")]:
        mod_data = {}
        mod_vars = [k for k in VARIABLES if VARIABLES[k]["module"] == mod]
        for var in mod_vars:
            if var not in df.columns:
                continue
            val = row[var]
            var_info = VARIABLES[var]
            opts = get_variable_options(var)

            if pd.isna(val):
                display_val = "（未答）"
            elif opts:
                display_val = opts.get(_safe_int(val), str(val))
            elif isinstance(val, float):
                display_val = round(val, 2)
            else:
                display_val = str(val)

            mod_data[var] = {
                "label": var_info["label"],
                "type": var_info["type"],
                "value": _safe_int(val) if _safe_int(val) is not None else (round(float(val), 2) if isinstance(val, float) and not pd.isna(val) else str(val)),
                "display": str(display_val),
                "dimension": var_info.get("dimension", ""),
            }

        detail[mod] = {
            "label": mod_label,
            "variables": mod_data,
        }

    # 计算得分
    computed_data = {}
    for var, var_info in COMPUTED_VARIABLES.items():
        if var in df.columns:
            val = row[var]
            opts = var_info.get("options", {})
            if pd.isna(val):
                computed_data[var] = {"label": var_info["label"], "value": None, "display": "（未计算）"}
            elif opts:
                computed_data[var] = {
                    "label": var_info["label"],
                    "value": _safe_int(val),
                    "display": opts.get(_safe_int(val), str(val)),
                }
            elif isinstance(val, float):
                computed_data[var] = {
                    "label": var_info["label"],
                    "value": round(float(val), 2),
                    "display": str(round(float(val), 2)),
                }
            else:
                computed_data[var] = {"label": var_info["label"], "value": _safe_int(val), "display": str(val)}

    detail["_computed"] = {"label": "计算得分", "variables": computed_data}

    # 查找前后ID
    if "id" in df.columns:
        ids = df["id"].tolist()
        idx = ids.index(resp_id) if resp_id in ids else -1
    else:
        idx = resp_id

    prev_id = None
    next_id = None
    if idx > 0:
        prev_id = int(df.iloc[idx - 1].get("id", idx - 1))
    if idx < len(df) - 1:
        next_id = int(df.iloc[idx + 1].get("id", idx + 1))

    return {
        "response_id": resp_id,
        "prev_id": prev_id,
        "next_id": next_id,
        "modules": detail,
    }
