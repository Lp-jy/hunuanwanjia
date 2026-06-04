/**
 * 工具函数
 */

// 全局变量配置缓存
let VAR_CONFIG = null;
let ALL_VARIABLES = {};
let MODULES = {};
let CATEGORICAL_VARS = [];

// 当前状态
let currentTab = "overview";
let currentFreqVar = null;
let currentResponseId = null;
let activeFilters = {};

/** 格式化百分比 */
function pct(n, total) {
  if (!total || total === 0) return "0%";
  return (n / total * 100).toFixed(1) + "%";
}

/** 安全获取值 */
function safeVal(v, defaultVal) {
  if (v === null || v === undefined) return defaultVal;
  return v;
}

/** 截断中文文本 */
function truncate(str, maxLen = 20) {
  if (!str) return "";
  if (str.length <= maxLen) return str;
  return str.slice(0, maxLen) + "...";
}

/** 获取变量标签 */
function varLabel(varName) {
  if (ALL_VARIABLES[varName]) return ALL_VARIABLES[varName].label;
  return varName;
}

/** 获取变量类型 */
function varType(varName) {
  if (ALL_VARIABLES[varName]) return ALL_VARIABLES[varName].type;
  return "unknown";
}

/** 获取值标签 */
function valueLabel(varName, val) {
  const opts = getOptions(varName);
  if (opts && opts[val] !== undefined) return opts[val];
  return String(val);
}

/** 获取选项 */
function getOptions(varName) {
  if (ALL_VARIABLES[varName] && ALL_VARIABLES[varName].options) {
    return ALL_VARIABLES[varName].options;
  }
  return null;
}

/** 选项数量 */
function nOptions(varName) {
  const opts = getOptions(varName);
  return opts ? Object.keys(opts).length : 0;
}

/** 格式化数值（保留2位小数，去除多余的0） */
function fmtNum(n, decimals = 2) {
  if (n === null || n === undefined || isNaN(n)) return "--";
  return parseFloat(Number(n).toFixed(decimals)).toString();
}

/** HTML转义 */
function escHtml(str) {
  if (!str) return "";
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

/** 显示/隐藏元素 */
function show(el) { if (typeof el === "string") el = document.getElementById(el); if (el) el.style.display = ""; }
function hide(el) { if (typeof el === "string") el = document.getElementById(el); if (el) el.style.display = "none"; }

/** 设置元素HTML */
function setHtml(id, html) { const el = document.getElementById(id); if (el) el.innerHTML = html; }

/** 设置元素文本 */
function setText(id, text) { const el = document.getElementById(id); if (el) el.textContent = text; }
