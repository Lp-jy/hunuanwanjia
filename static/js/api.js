/**
 * API 调用封装
 */

const API_BASE = "/api";

async function apiGet(path) {
  const resp = await fetch(API_BASE + path);
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || `HTTP ${resp.status}`);
  }
  return resp.json();
}

async function apiPost(path, data = {}) {
  const resp = await fetch(API_BASE + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || `HTTP ${resp.status}`);
  }
  return resp.json();
}

async function apiDelete(path) {
  const resp = await fetch(API_BASE + path, { method: "DELETE" });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || `HTTP ${resp.status}`);
  }
  return resp.json();
}

async function apiDownload(path, filename) {
  const resp = await fetch(API_BASE + path);
  if (!resp.ok) throw new Error("下载失败");
  const blob = await resp.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

/** 上传文件 */
async function uploadData(file) {
  const formData = new FormData();
  formData.append("file", file);
  const resp = await fetch(API_BASE + "/upload", { method: "POST", body: formData });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.error || "上传失败");
  }
  return resp.json();
}

// ---- 便捷API ----

async function fetchConfig() {
  return apiGet("/config/variables");
}

async function fetchStatus() {
  return apiGet("/status");
}

async function fetchOverview() {
  return apiGet("/overview/summary");
}

async function fetchTimeline() {
  return apiGet("/overview/timeline");
}

async function fetchDemographics() {
  return apiGet("/overview/demographics");
}

async function fetchFrequency(variable) {
  return apiGet(`/frequency/${variable}`);
}

async function fetchModuleFrequencies(module) {
  return apiGet(`/frequency/module/${module}`);
}

async function fetchLikertStats() {
  return apiGet("/stats/likert");
}

async function fetchDimensionStats() {
  return apiGet("/stats/dimensions");
}

async function fetchAdlStats() {
  return apiGet("/stats/adl");
}

async function fetchCrosstab(rowVar, colVar) {
  return apiPost("/crosstab", { row_var: rowVar, col_var: colVar });
}

async function fetchCrosstabPresets() {
  return apiGet("/crosstab/presets");
}

async function fetchResponses(page = 1, pageSize = 20) {
  return apiGet(`/responses?page=${page}&page_size=${pageSize}`);
}

async function fetchResponseDetail(respId) {
  return apiGet(`/responses/${respId}`);
}

async function setFilters(filters) {
  return apiPost("/filter", { filters });
}

async function clearFiltersApi() {
  return apiDelete("/filter");
}

async function loadSampleData() {
  return apiPost("/upload-sample");
}

function doExport(type) {
  const files = {
    excel: "护暖万家_调查数据_完整版.xlsx",
    csv: "护暖万家_调查数据.csv",
    spss: "护暖万家_SPSS导入数据.xlsx",
  };
  return apiDownload(`/export/${type}`, files[type]);
}
