# -*- coding: utf-8 -*-
"""
护暖万家 · 问卷数据可视化后台 — Flask 服务器
"""

import os
import json
import io
import uuid
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, session, send_file, g

from config import (
    VARIABLES, COMPUTED_VARIABLES, MODULES, DIMENSION_ITEMS,
    LIKERT5_OPTIONS, LIKERT5_IMPACT, LIKERT5_SATISFACTION, LIKERT4_USEFUL,
    get_variable_options, get_all_likert_variables, get_all_categorical_variables,
    get_module_variables,
)
from data_model import load_data
from analysis_engine import (
    get_overview_summary, get_overview_timeline,
    get_frequency, get_module_frequencies,
    get_descriptive_stats, get_dimension_stats, get_adl_stats,
    compute_crosstab,
    get_response_list, get_response_detail,
)
from export_engine import export_excel, export_csv, export_spss

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = os.environ.get("SECRET_KEY", "hunuanwanjia-survey-2026")

# ---- 全局数据存储（服务端内存）----
DATA_STORE = {}  # {session_id: {"df": DataFrame, "metadata": dict, "filters": dict}}


def get_data():
    """获取当前会话的数据"""
    sid = session.get("data_id")
    if not sid or sid not in DATA_STORE:
        return None, None
    store = DATA_STORE[sid]
    df = store["df"].copy()

    # 应用筛选
    filters = store.get("filters", {})
    for var, allowed_values in filters.items():
        if var in df.columns and allowed_values:
            df = df[df[var].isin(allowed_values)]

    return df, store


def get_raw_store():
    """获取原始存储（不应用筛选）"""
    sid = session.get("data_id")
    if not sid or sid not in DATA_STORE:
        return None
    return DATA_STORE[sid]


# ============================================================
# 主页
# ============================================================
@app.route("/")
def index():
    return app.send_static_file("index.html")


# ============================================================
# 数据管理
# ============================================================
@app.route("/api/upload", methods=["POST"])
def upload():
    """上传数据文件"""
    if "file" not in request.files:
        return jsonify({"error": "未选择文件"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "未选择文件"}), 400

    try:
        content = file.read().decode("utf-8-sig")

        # 检测文件类型
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            file_type = "csv"
        else:
            file_type = "json"

        df, metadata, warnings = load_data(content, file_type)

        # 存储到会话
        sid = str(uuid.uuid4())[:8]
        session["data_id"] = sid
        DATA_STORE[sid] = {
            "df": df,
            "metadata": metadata,
            "filters": {},
            "filename": file.filename,
        }

        return jsonify({
            "status": "ok",
            "data_id": sid,
            "n_records": int(metadata["n_records"]),
            "n_columns": int(metadata["n_columns"]),
            "filename": file.filename,
            "warnings": warnings,
            "columns": metadata["columns"],
        })

    except Exception as e:
        return jsonify({"error": f"数据加载失败：{str(e)}"}), 400


@app.route("/api/status")
def status():
    """获取当前数据状态"""
    store = get_raw_store()
    if store is None:
        return jsonify({"loaded": False})

    df = store["df"]
    n_total = len(df)
    filters = store.get("filters", {})
    df_filtered = df.copy()
    for var, allowed_values in filters.items():
        if var in df_filtered.columns and allowed_values:
            df_filtered = df_filtered[df_filtered[var].isin(allowed_values)]

    return jsonify({
        "loaded": True,
        "filename": store.get("filename", ""),
        "n_total": n_total,
        "n_filtered": len(df_filtered),
        "active_filters": filters,
        "columns": store["metadata"]["columns"],
    })


@app.route("/api/upload-sample", methods=["POST"])
def upload_sample():
    """加载内置示例数据（用于演示）"""
    try:
        sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_data.json")
        if not os.path.exists(sample_path):
            return jsonify({"error": "示例数据文件不存在，请先上传真实数据"}), 404

        with open(sample_path, "r", encoding="utf-8") as f:
            content = f.read()

        df, metadata, warnings = load_data(content, "json")

        sid = str(uuid.uuid4())[:8]
        session["data_id"] = sid
        DATA_STORE[sid] = {
            "df": df,
            "metadata": metadata,
            "filters": {},
            "filename": "示例数据 (sample_data.json)",
        }

        return jsonify({
            "status": "ok",
            "data_id": sid,
            "n_records": int(metadata["n_records"]),
            "n_columns": int(metadata["n_columns"]),
            "filename": "示例数据",
            "warnings": warnings,
        })
    except Exception as e:
        return jsonify({"error": f"加载示例数据失败：{str(e)}"}), 500


# ============================================================
# 筛选器
# ============================================================
@app.route("/api/filter", methods=["POST"])
def set_filter():
    """设置筛选条件"""
    store = get_raw_store()
    if store is None:
        return jsonify({"error": "请先上传数据"}), 400

    data = request.get_json() or {}
    filters = data.get("filters", {})

    # 验证并清理筛选条件
    clean_filters = {}
    for var, values in filters.items():
        if not isinstance(values, list):
            values = [values]
        # 转换值为整数（如果可能）
        clean_values = []
        for v in values:
            try:
                if isinstance(v, float) and v == int(v):
                    clean_values.append(int(v))
                elif isinstance(v, str):
                    clean_values.append(int(v))
                else:
                    clean_values.append(v)
            except (ValueError, TypeError):
                clean_values.append(v)
        clean_filters[var] = clean_values

    store["filters"] = clean_filters

    # 计算筛选后数量
    df = store["df"]
    df_f = df.copy()
    for var, allowed_values in clean_filters.items():
        if var in df_f.columns and allowed_values:
            df_f = df_f[df_f[var].isin(allowed_values)]

    return jsonify({
        "applied_filters": clean_filters,
        "n_total": len(df),
        "n_filtered": len(df_f),
    })


@app.route("/api/filter", methods=["DELETE"])
def clear_filter():
    """清除筛选条件"""
    store = get_raw_store()
    if store is None:
        return jsonify({"error": "请先上传数据"}), 400

    store["filters"] = {}
    return jsonify({"status": "ok", "n_total": len(store["df"]), "n_filtered": len(store["df"])})


# ============================================================
# 总览仪表盘
# ============================================================
@app.route("/api/overview/summary")
def overview_summary():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_overview_summary(df))


@app.route("/api/overview/timeline")
def overview_timeline():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_overview_timeline(df))


@app.route("/api/overview/demographics")
def overview_demographics():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify({
        "gender": get_frequency(df, "A2"),
        "age_group": get_frequency(df, "Age_Group"),
        "living": get_frequency(df, "A5"),
        "adl_grade": get_frequency(df, "ADL_Grade"),
        "education": get_frequency(df, "A6"),
    })


# ============================================================
# 频率分析
# ============================================================
@app.route("/api/frequency/<variable>")
def frequency(variable):
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_frequency(df, variable))


@app.route("/api/frequency/module/<module>")
def frequency_module(module):
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_module_frequencies(df, module))


# ============================================================
# 描述统计
# ============================================================
@app.route("/api/stats/likert")
def stats_likert():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_descriptive_stats(df))


@app.route("/api/stats/dimensions")
def stats_dimensions():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_dimension_stats(df))


@app.route("/api/stats/adl")
def stats_adl():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400
    return jsonify(get_adl_stats(df))


# ============================================================
# 交叉分析
# ============================================================
@app.route("/api/crosstab", methods=["POST"])
def crosstab():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    data = request.get_json() or {}
    row_var = data.get("row_var", "A2")
    col_var = data.get("col_var", "Need_High")
    return jsonify(compute_crosstab(df, row_var, col_var))


@app.route("/api/crosstab/presets")
def crosstab_presets():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    presets = [
        {"row": "A2", "col": "Need_High", "label": "性别 × 需求水平"},
        {"row": "Age_Group", "col": "Need_High", "label": "年龄组 × 需求水平"},
        {"row": "A5", "col": "Need_High", "label": "居住方式 × 需求水平"},
        {"row": "Age_Group", "col": "D3", "label": "年龄组 × 服务形式偏好"},
        {"row": "EmptyNest", "col": "Need_High", "label": "空巢/独居 × 需求水平"},
        {"row": "ADL_Grade", "col": "Need_High", "label": "ADL等级 × 需求水平"},
    ]

    results = []
    for p in presets:
        result = compute_crosstab(df, p["row"], p["col"])
        result["preset_label"] = p["label"]
        results.append(result)

    return jsonify(results)


# ============================================================
# 个体查看
# ============================================================
@app.route("/api/responses")
def responses_list():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    page = request.args.get("page", 1, type=int)
    page_size = request.args.get("page_size", 20, type=int)
    result = get_response_list(df, page, page_size)
    return jsonify(result)


@app.route("/api/responses/<resp_id>")
def response_detail(resp_id):
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    result = get_response_detail(df, resp_id)
    if result is None:
        return jsonify({"error": "未找到该答卷"}), 404
    return jsonify(result)


# ============================================================
# 数据导出
# ============================================================
@app.route("/api/export/excel")
def export_excel_route():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    output = export_excel(df)
    return send_file(
        output,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="护暖万家_调查数据_完整版.xlsx",
    )


@app.route("/api/export/csv")
def export_csv_route():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    output = export_csv(df)
    return send_file(
        output,
        mimetype="text/csv",
        as_attachment=True,
        download_name="护暖万家_调查数据.csv",
    )


@app.route("/api/export/spss")
def export_spss_route():
    df, _ = get_data()
    if df is None:
        return jsonify({"error": "请先上传数据"}), 400

    output = export_spss(df)
    return send_file(
        output,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="护暖万家_SPSS导入数据.xlsx",
    )


# ============================================================
# 配置API（供前端使用）
# ============================================================
@app.route("/api/config/variables")
def config_variables():
    """提供变量配置给前端"""
    # 合并 VARIABLES 和 COMPUTED_VARIABLES
    all_vars = {}
    for k, v in VARIABLES.items():
        all_vars[k] = {
            "label": v["label"],
            "type": v["type"],
            "module": v["module"],
            "dimension": v.get("dimension", ""),
            "dim_label": v.get("dim_label", ""),
            "options": get_variable_options(k),
        }
    for k, v in COMPUTED_VARIABLES.items():
        all_vars[k] = {
            "label": v["label"],
            "type": v.get("type", "computed"),
            "module": v.get("module", ""),
            "options": v.get("options", {}),
            "dim_label": v.get("dim_label", ""),
        }
    return jsonify({
        "variables": all_vars,
        "modules": MODULES,
        "dimensions": dict((k, v) for k, v in DIMENSION_ITEMS.items()),
        "likert5_options": LIKERT5_OPTIONS,
        "likert5_impact": LIKERT5_IMPACT,
        "likert5_satisfaction": LIKERT5_SATISFACTION,
        "likert4_useful": LIKERT4_USEFUL,
        "categorical_variables": get_all_categorical_variables(),
        "survey_title": "社区老年人健康护理服务需求调查问卷",
    })


# ============================================================
# 在线问卷收集
# ============================================================
SUBMISSIONS_FILE = os.path.join(os.path.dirname(__file__), "data", "submissions.json")


def load_submissions():
    """加载已存储的问卷提交"""
    if os.path.exists(SUBMISSIONS_FILE):
        with open(SUBMISSIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_submission(record):
    """保存单条问卷提交"""
    submissions = load_submissions()
    submissions.append(record)
    with open(SUBMISSIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(submissions, f, ensure_ascii=False, indent=2)
    return len(submissions)


@app.route("/survey")
def survey_page():
    """问卷填写页面"""
    return app.send_static_file("survey.html")


@app.route("/survey/thanks")
def survey_thanks():
    """提交完成页面"""
    return app.send_static_file("survey-thanks.html")


@app.route("/api/submit", methods=["POST"])
def submit_survey():
    """接收问卷提交"""
    try:
        record = request.get_json()
        if not record:
            return jsonify({"error": "未收到数据"}), 400

        # 添加时间戳和ID
        record["id"] = load_submissions().__len__() + 1
        record["timestamp"] = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 保存
        count = save_submission(record)

        # 同时更新到当前数据存储（如果dashboard已加载）
        sid = session.get("data_id")
        if sid and sid in DATA_STORE:
            try:
                from data_model import normalize_records, to_dataframe, compute_scores
                records, _ = normalize_records([record])
                df_new = to_dataframe(records)
                df_new = compute_scores(df_new)
                DATA_STORE[sid]["df"] = pd.concat([DATA_STORE[sid]["df"], df_new], ignore_index=True)
                DATA_STORE[sid]["metadata"]["n_records"] = len(DATA_STORE[sid]["df"])
            except Exception:
                pass  # 静默更新失败，下次上传会包含

        return jsonify({
            "status": "ok",
            "message": "提交成功！感谢您的参与。",
            "record_id": record["id"],
            "total_submissions": count,
        })
    except Exception as e:
        return jsonify({"error": f"提交失败：{str(e)}"}), 500


@app.route("/api/load-submissions")
def load_submissions_api():
    """将服务器存储的所有问卷加载到仪表盘"""
    submissions = load_submissions()
    if not submissions:
        return jsonify({"error": "暂无提交数据"}), 404

    try:
        df, metadata, warnings = load_data(json.dumps(submissions), "json")

        sid = session.get("data_id")
        if not sid:
            sid = str(__import__("uuid").uuid4())[:8]
            session["data_id"] = sid

        DATA_STORE[sid] = {
            "df": df,
            "metadata": metadata,
            "filters": {},
            "filename": f"在线收集 ({len(submissions)} 份)",
        }

        return jsonify({
            "status": "ok",
            "n_records": int(metadata["n_records"]),
            "n_columns": int(metadata["n_columns"]),
            "filename": f"在线收集 ({len(submissions)} 份)",
            "warnings": warnings,
        })
    except Exception as e:
        return jsonify({"error": f"加载失败：{str(e)}"}), 500


@app.route("/api/submissions/count")
def submissions_count():
    """获取当前提交数量"""
    submissions = load_submissions()
    return jsonify({"count": len(submissions)})


# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("  护暖万家 · 问卷数据可视化后台")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=True)
