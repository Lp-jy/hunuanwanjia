/**
 * 主应用控制器 — SPA路由、Tab管理、事件绑定
 */

// ============================================================
// 初始化
// ============================================================
document.addEventListener("DOMContentLoaded", async () => {
  try {
    await loadConfig();
    await checkStatus();
    setupUploadListeners();
    setupPresetButtons();
    setupFilterListeners();
  } catch (err) {
    console.error("初始化失败:", err);
  }
});

async function loadConfig() {
  try {
    const config = await fetchConfig();
    ALL_VARIABLES = config.variables || {};
    MODULES = config.modules || {};
    CATEGORICAL_VARS = config.categorical_variables || [];
    buildVarTree();
    buildCrosstabSelects();
  } catch (err) {
    console.warn("加载配置失败，使用默认配置:", err);
  }
}

async function checkStatus() {
  try {
    const status = await fetchStatus();
    if (status.loaded) {
      updateStatusUI(status);
    }
  } catch (err) {
    // 未加载数据，忽略
  }
}

function updateStatusUI(status) {
  const el = document.getElementById("dataStatus");
  if (status.loaded) {
    el.textContent = `✅ ${status.filename} (${status.n_filtered}/${status.n_total} 条)`;
    el.classList.add("loaded");
  } else {
    el.textContent = "未加载数据";
    el.classList.remove("loaded");
  }
}

// ============================================================
// 上传
// ============================================================
function setupUploadListeners() {
  const zone = document.getElementById("uploadZone");
  const input = document.getElementById("fileInput");

  zone.addEventListener("click", () => input.click());
  zone.addEventListener("dragover", (e) => { e.preventDefault(); zone.classList.add("dragover"); });
  zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file) handleUpload(file);
  });
  input.addEventListener("change", () => {
    if (input.files[0]) handleUpload(input.files[0]);
  });
}

function showUploadModal() {
  document.getElementById("uploadModal").classList.add("show");
}
function hideUploadModal() {
  document.getElementById("uploadModal").classList.remove("show");
  document.getElementById("uploadProgress").style.display = "none";
}

async function handleUpload(file) {
  const progress = document.getElementById("uploadProgress");
  const msg = document.getElementById("uploadMsg");
  progress.style.display = "block";
  msg.textContent = "正在解析数据...";

  try {
    const result = await uploadData(file);
    progress.style.display = "none";
    hideUploadModal();

    await checkStatus();
    await refreshAllViews();
    showToast(`✅ 成功加载 ${result.n_records} 条记录`);
  } catch (err) {
    msg.textContent = `❌ ${err.message}`;
  }
}

async function loadSample() {
  try {
    const result = await loadSampleData();
    await checkStatus();
    await refreshAllViews();
    showToast(`✅ 已加载示例数据 (${result.n_records} 条)`);
  } catch (err) {
    showToast(`❌ ${err.message}`);
  }
}

// ============================================================
/** 从服务器加载在线收集的数据 */
async function loadServerData() {
  try {
    const result = await apiPost("/load-submissions");
    if (result.status === "ok") {
      await checkStatus();
      await refreshAllViews();
      showToast(`✅ 已加载 ${result.n_records} 份在线收集的问卷`);
    }
  } catch (err) {
    showToast(`❌ ${err.message || "暂无在线收集的数据，请先通过问卷页面提交"}`);
  }
}

// Tab 切换
// ============================================================
async function switchTab(tabName) {
  currentTab = tabName;
  // 更新tab按钮状态
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.querySelector(`[data-tab="${tabName}"]`)?.classList.add("active");
  // 切换内容
  document.querySelectorAll(".tab-content").forEach(s => s.classList.remove("active"));
  const tabEl = document.getElementById(`tab-${tabName}`);
  if (tabEl) tabEl.classList.add("active");

  // 加载对应数据
  disposeAllCharts();
  switch (tabName) {
    case "overview": await loadOverview(); break;
    case "frequency": await loadFrequencyTab(); break;
    case "stats": await loadStats(); break;
    case "crosstab": break; // 用户主动触发
    case "responses": await loadResponseList(1); break;
    case "export": await loadExportInfo(); break;
  }
}

// ============================================================
// Tab 1: 数据总览
// ============================================================
async function loadOverview() {
  try {
    const [summary, timeline, demographics] = await Promise.all([
      fetchOverview(),
      fetchTimeline(),
      fetchDemographics(),
    ]);

    // 统计卡片
    setText("statCards", ""); // 重新渲染
    const cardsHtml = `
      <div class="stat-card"><div class="stat-value">${summary.n_total}</div><div class="stat-label">总答卷数</div></div>
      <div class="stat-card"><div class="stat-value">${summary.n_valid}</div><div class="stat-label">有效问卷</div></div>
      <div class="stat-card"><div class="stat-value">${summary.completion_rate}%</div><div class="stat-label">完成率</div></div>
      <div class="stat-card"><div class="stat-value" style="font-size:13px">${summary.date_range || "--"}</div><div class="stat-label">日期范围</div></div>
    `;
    document.getElementById("statCards").innerHTML = cardsHtml;

    // 时间线
    if (timeline && timeline.length > 0) {
      renderLine("chart-timeline", timeline.map(t => t.date), timeline.map(t => t.count));
    }

    // 年龄分布
    if (demographics.age_group && demographics.age_group.frequencies) {
      const f = demographics.age_group.frequencies;
      renderVBar("chart-age", f.map(x => x.label), f.map(x => x.count));
    }

    // 性别
    if (demographics.gender && demographics.gender.frequencies) {
      const f = demographics.gender.frequencies;
      renderPie("chart-gender", f.map(x => ({ name: x.label, value: x.count })));
    }

    // 居住方式
    if (demographics.living && demographics.living.frequencies) {
      const f = demographics.living.frequencies;
      renderPie("chart-living", f.map(x => ({ name: x.label, value: x.count })));
    }

    // ADL等级
    if (demographics.adl_grade && demographics.adl_grade.frequencies) {
      const f = demographics.adl_grade.frequencies;
      renderPie("chart-adl", f.map(x => ({ name: x.label, value: x.count })));
    }

    // 模块完成率
    if (summary.module_completion) {
      const mods = Object.entries(summary.module_completion);
      renderVBar("chart-completion", mods.map(([k]) => MODULES[k] || k), mods.map(([, v]) => v));
    }
  } catch (err) {
    console.error("加载总览失败:", err);
  }
}

// ============================================================
// Tab 2: 频率分析
// ============================================================
function buildVarTree() {
  const tree = document.getElementById("varTree");
  if (!tree) return;
  const moduleOrder = ["A", "B", "C", "D", "E", "F"];
  let html = "";

  moduleOrder.forEach(mod => {
    const modVars = Object.entries(ALL_VARIABLES)
      .filter(([k, v]) => v.module === mod && v.type !== "text" && v.type !== "computed")
      .sort((a, b) => a[0].localeCompare(b[0], undefined, { numeric: true }));

    if (modVars.length === 0) return;

    html += `<div class="mod-group">`;
    html += `<div class="mod-header" onclick="toggleModGroup(this)">▾ ${MODULES[mod] || mod} (${modVars.length})</div>`;
    html += `<div class="mod-items">`;

    // C模块按维度分组
    if (mod === "C") {
      ["dim1", "dim2", "dim3"].forEach(dimKey => {
        const dimVars = modVars.filter(([k, v]) => v.dimension === dimKey);
        if (dimVars.length > 0) {
          html += `<div class="dim-label">${dimVars[0][1].dim_label || dimKey}</div>`;
          dimVars.forEach(([k, v]) => {
            html += `<div class="var-item" data-var="${k}" onclick="selectFreqVar('${k}')">${k} ${v.label}</div>`;
          });
        }
      });
    } else {
      modVars.forEach(([k, v]) => {
        html += `<div class="var-item" data-var="${k}" onclick="selectFreqVar('${k}')">${k} ${v.label}</div>`;
      });
    }

    html += `</div></div>`;
  });

  tree.innerHTML = html;
}

function toggleModGroup(header) {
  const items = header.nextElementSibling;
  if (items) {
    const isHidden = items.style.display === "none";
    items.style.display = isHidden ? "" : "none";
    header.textContent = header.textContent.replace(isHidden ? "▸" : "▾", isHidden ? "▾" : "▸");
  }
}

async function selectFreqVar(varName) {
  currentFreqVar = varName;
  // 高亮
  document.querySelectorAll(".var-item").forEach(el => el.classList.remove("active"));
  const activeEl = document.querySelector(`.var-item[data-var="${varName}"]`);
  if (activeEl) activeEl.classList.add("active");

  // 显示加载状态
  setHtml("freqMain", `<div class="freq-placeholder">⏳ 正在加载 ${varLabel(varName)}...</div>`);

  try {
    const result = await fetchFrequency(varName);
    renderFrequencyView(result);
  } catch (err) {
    setHtml("freqMain", `<div class="freq-placeholder">❌ 加载失败: ${err.message}</div>`);
  }
}

function renderFrequencyView(result) {
  const { variable, label, type, total_n, valid_n, missing_n, frequencies, text_responses } = result;

  let html = `<h3 style="margin-bottom:8px">${variable} — ${label}</h3>`;
  html += `<div style="font-size:13px;color:var(--text-secondary);margin-bottom:16px">总样本: ${total_n} | 有效: ${valid_n} | 缺失: ${missing_n}</div>`;

  // 图表区域（非文本类型）
  if (frequencies && frequencies.length > 0 && type !== "text") {
    html += `<div class="chart-box freq-chart" id="chart-frequency" style="height:350px;margin-bottom:16px"></div>`;
  }

  // 数据表
  if (type === "text" && text_responses) {
    html += `<div class="table-wrap"><table class="data-table">
      <thead><tr><th>#</th><th>回答内容</th></tr></thead><tbody>`;
    text_responses.forEach((t, i) => {
      html += `<tr><td>${i + 1}</td><td>${escHtml(t)}</td></tr>`;
    });
    html += `</tbody></table></div>`;
  } else if (frequencies && frequencies.length > 0) {
    html += `<div class="table-wrap"><table class="data-table">
      <thead><tr><th>选项</th><th>频数</th><th>百分比</th><th>可视化</th></tr></thead><tbody>`;
    const maxCount = Math.max(...frequencies.map(f => f.count), 1);
    frequencies.forEach(f => {
      const barWidth = (f.count / maxCount * 100).toFixed(0);
      html += `<tr>
        <td>${f.label}</td>
        <td class="num">${f.count}</td>
        <td class="num">${f.percentage}%</td>
        <td><div style="background:var(--primary-light);height:16px;width:${barWidth}%;border-radius:3px;min-width:2px"></div></td>
      </tr>`;
    });
    html += `</tbody></table></div>`;
  }

  document.getElementById("freqMain").innerHTML = html;

  // 渲染图表
  if (frequencies && frequencies.length > 0 && type !== "text") {
    setTimeout(() => renderFrequencyChart("chart-frequency", result), 100);
  }
}

async function loadFrequencyTab() {
  if (currentFreqVar) {
    await selectFreqVar(currentFreqVar);
  }
}

// ============================================================
// Tab 3: 描述统计
// ============================================================
async function loadStats() {
  try {
    const [likertStats, dimStats, adlStats] = await Promise.all([
      fetchLikertStats(),
      fetchDimensionStats(),
      fetchAdlStats(),
    ]);

    // 维度得分卡片
    const dimIds = {
      dim1: { id: "dimCards", accent: "accent1" },
      dim2: { accent: "accent2" },
      dim3: { accent: "accent3" },
      total: { accent: "accent4" },
    };
    let cardsHtml = "";
    Object.entries(dimStats).forEach(([key, val]) => {
      const acc = dimIds[key]?.accent || "";
      cardsHtml += `<div class="stat-card ${acc}">
        <div class="stat-value">${fmtNum(val.mean)}</div>
        <div class="stat-label">${val.label}<br><small>±${fmtNum(val.std)} | N=${val.n}</small></div>
      </div>`;
    });
    document.getElementById("dimCards").innerHTML = cardsHtml;

    // Likert均值柱状图
    if (likertStats.length > 0) {
      const cVars = likertStats.filter(s => s.variable.startsWith("C"));
      if (cVars.length > 0) {
        renderMeanBar("chart-likert-bar",
          cVars.map(s => s.label),
          cVars.map(s => s.mean),
          cVars.map(s => s.std)
        );
      }
    }

    // ADL直方图
    if (adlStats.b_total && adlStats.b_total.histogram) {
      renderHistogram("chart-adl-hist", adlStats.b_total.histogram);
    }

    // Likert表格
    let tableHtml = "";
    likertStats.forEach((s, i) => {
      const cls = i < 5 ? "highlight" : "";
      tableHtml += `<tr class="${cls}">
        <td>${s.variable}</td>
        <td>${s.label}</td>
        <td class="num">${fmtNum(s.mean)}</td>
        <td class="num">${fmtNum(s.std)}</td>
        <td class="num">${fmtNum(s.median)}</td>
        <td class="num">${s.min}</td>
        <td class="num">${s.max}</td>
        <td class="num">${s.n}</td>
      </tr>`;
    });
    document.querySelector("#table-likert tbody").innerHTML = tableHtml;

    // 维度得分详细
    const dimStatsDiv = document.getElementById("dimStatsDetail");
    if (dimStatsDiv) {
      dimStatsDiv.innerHTML = "<pre>" + JSON.stringify(dimStats, null, 2) + "</pre>";
    }
  } catch (err) {
    console.error("加载描述统计失败:", err);
  }
}

// ============================================================
// Tab 4: 交叉分析
// ============================================================
function buildCrosstabSelects() {
  const rowSel = document.getElementById("crosstabRow");
  const colSel = document.getElementById("crosstabCol");
  if (!rowSel || !colSel) return;

  const options = CATEGORICAL_VARS.map(v => {
    const label = ALL_VARIABLES[v]?.label || v;
    return `<option value="${v}">${v} — ${label}</option>`;
  }).join("");

  rowSel.innerHTML = options;
  colSel.innerHTML = options;

  // 默认选中
  if (CATEGORICAL_VARS.includes("A5")) rowSel.value = "A5";
  if (CATEGORICAL_VARS.includes("Need_High")) colSel.value = "Need_High";
}

function setupPresetButtons() {
  document.querySelectorAll(".preset-btn").forEach(btn => {
    btn.addEventListener("click", function () {
      const row = this.dataset.row;
      const col = this.dataset.col;
      document.getElementById("crosstabRow").value = row;
      document.getElementById("crosstabCol").value = col;
      runCrosstab();
    });
  });
}

async function runCrosstab() {
  const rowVar = document.getElementById("crosstabRow").value;
  const colVar = document.getElementById("crosstabCol").value;
  const resultsDiv = document.getElementById("crosstabResults");

  if (!rowVar || !colVar) {
    resultsDiv.innerHTML = '<div class="crosstab-placeholder">请选择行变量和列变量</div>';
    return;
  }

  resultsDiv.innerHTML = '<div class="crosstab-placeholder">⏳ 正在分析...</div>';

  try {
    const result = await fetchCrosstab(rowVar, colVar);
    renderCrosstabResult(result, resultsDiv);
  } catch (err) {
    resultsDiv.innerHTML = `<div class="crosstab-placeholder">❌ 分析失败: ${err.message}</div>`;
  }
}

function renderCrosstabResult(result, container) {
  const { row_label, col_label, table, chi_square, n } = result;
  if (!table || table.length === 0) {
    container.innerHTML = '<div class="crosstab-placeholder">数据不足，无法生成交叉表</div>';
    return;
  }

  // 唯一的行列值
  const rows = [...new Set(table.map(t => t.row))];
  const cols = [...new Set(table.map(t => t.col))];

  let html = `<h3>${row_label} × ${col_label} <span style="font-size:13px;font-weight:normal;color:var(--text-secondary)">(N=${n})</span></h3>`;

  // 交叉表
  html += '<div class="table-wrap"><table class="crosstab-table"><thead><tr><th></th>';
  cols.forEach(col => { html += `<th>${col}</th>`; });
  html += '<th>合计</th></tr></thead><tbody>';

  rows.forEach(row => {
    html += `<tr><th>${row}</th>`;
    let rowTotal = 0;
    cols.forEach(col => {
      const entry = table.find(t => t.row === row && t.col === col);
      const cnt = entry ? entry.count : 0;
      rowTotal += cnt;
      html += `<td>${cnt}<br><small>(${entry ? entry.row_pct + '%' : '0%'})</small></td>`;
    });
    html += `<td><strong>${rowTotal}</strong></td></tr>`;
  });

  // 合计行
  html += '<tr><th>合计</th>';
  cols.forEach(col => {
    const colTotal = table.filter(t => t.col === col).reduce((s, t) => s + t.count, 0);
    html += `<td><strong>${colTotal}</strong></td>`;
  });
  html += `<td><strong>${n}</strong></td></tr>`;
  html += '</tbody></table></div>';

  // 卡方检验
  if (chi_square) {
    html += `<div class="chi-square-result">
      <strong>卡方检验：</strong> χ² = ${chi_square.statistic}, df = ${chi_square.dof}, p = ${chi_square.p_value}
      ${chi_square.significant ? '<span class="sig"> ★ 显著 (p < 0.05)</span>' : '<span class="not-sig"> (不显著)</span>'}
    </div>`;
  }

  // 图表
  html += '<div class="chart-box" id="chart-crosstab" style="height:350px;margin-top:16px"></div>';

  container.innerHTML = html;

  // 渲染图表
  setTimeout(() => renderCrosstabChart("chart-crosstab", result), 100);
}

// ============================================================
// Tab 5: 个体查看
// ============================================================
async function loadResponseList(page = 1) {
  try {
    const result = await fetchResponses(page);
    const listDiv = document.getElementById("responseList");
    let html = `<div style="padding:8px 12px;font-size:12px;color:var(--text-secondary)">共 ${result.total} 条 | 第 ${result.page}/${result.total_pages} 页</div>`;

    result.responses.forEach(r => {
      const id = r.id || r.idx;
      const gender = r.A2 || "--";
      const age = r.A1 || "--";
      html += `<div class="response-list-item" data-id="${id}" onclick="viewResponse(${id})">
        <strong>#${id}</strong> | ${age}岁 | ${gender}
      </div>`;
    });

    listDiv.innerHTML = html;

    // 自动查看第一条
    if (result.responses.length > 0 && !currentResponseId) {
      viewResponse(result.responses[0].id || result.responses[0].idx);
    }
  } catch (err) {
    console.error("加载响应列表失败:", err);
  }
}

async function viewResponse(respId) {
  currentResponseId = respId;
  // 高亮
  document.querySelectorAll(".response-list-item").forEach(el => el.classList.remove("active"));
  const activeEl = document.querySelector(`.response-list-item[data-id="${respId}"]`);
  if (activeEl) activeEl.classList.add("active");

  document.getElementById("responseDetail").innerHTML = '<div class="placeholder">⏳ 加载中...</div>';

  try {
    const result = await fetchResponseDetail(respId);
    renderResponseDetail(result);
  } catch (err) {
    document.getElementById("responseDetail").innerHTML = `<div class="placeholder">❌ ${err.message}</div>`;
  }
}

function renderResponseDetail(result) {
  const { response_id, prev_id, next_id, modules } = result;

  setText("responseInfo", `答卷 #${response_id}`);
  if (prev_id) document.querySelector(".response-nav .btn-outline:first-child").dataset.targetId = prev_id;
  if (next_id) document.querySelector(".response-nav .btn-outline:nth-child(3)").dataset.targetId = next_id;

  let html = "";
  // 模块数据
  for (const [modKey, modData] of Object.entries(modules)) {
    if (modKey === "_computed") continue;
    html += `<div class="response-module"><h4>${modData.label}</h4>`;
    for (const [varName, varData] of Object.entries(modData.variables)) {
      const cls = varData.display === "（未答）" ? "missing" : "";
      html += `<div class="response-row">
        <span class="q-label">${varName} ${varData.label}</span>
        <span class="q-value ${cls}">${escHtml(varData.display)}</span>
      </div>`;
    }
    html += `</div>`;
  }

  // 计算得分
  if (modules._computed) {
    const comp = modules._computed;
    html += `<div class="computed-box"><h4>📊 ${comp.label}</h4>`;
    for (const [varName, varData] of Object.entries(comp.variables)) {
      html += `<div class="response-row">
        <span class="q-label">${varName} ${varData.label}</span>
        <span class="q-value">${escHtml(varData.display)}</span>
      </div>`;
    }
    html += `</div>`;
  }

  document.getElementById("responseDetail").innerHTML = html;
}

async function navResponse(direction) {
  if (!currentResponseId) return;
  try {
    const result = await fetchResponseDetail(currentResponseId);
    const targetId = direction === "prev" ? result.prev_id : result.next_id;
    if (targetId !== null && targetId !== undefined) {
      viewResponse(targetId);
    }
  } catch (err) {
    console.error("导航失败:", err);
  }
}

async function jumpResponse() {
  const id = parseInt(document.getElementById("responseJumper").value);
  if (id) viewResponse(id);
}

// ============================================================
// Tab 6: 数据导出
// ============================================================
async function loadExportInfo() {
  try {
    const status = await fetchStatus();
    let html = `<table class="data-table">
      <tr><td>当前数据文件</td><td><strong>${status.filename || "--"}</strong></td></tr>
      <tr><td>总记录数</td><td><strong>${status.n_total}</strong></td></tr>
      <tr><td>当前筛选后</td><td><strong>${status.n_filtered}</strong> 条（导出将包含筛选后的数据）</td></tr>
      <tr><td>变量总数</td><td><strong>${status.columns ? status.columns.length : "--"}</strong></td></tr>
    </table>`;
    document.getElementById("exportInfo").innerHTML = html;
  } catch (err) {
    document.getElementById("exportInfo").innerHTML = '<p class="text-muted">请先上传数据</p>';
  }
}

// ============================================================
// 筛选器
// ============================================================
const FILTERABLE_VARS = ["A2", "Age_Group", "A5", "A6", "A8", "ADL_Grade", "ChronicGroup", "EmptyNest", "A18", "A10"];

function setupFilterListeners() {
  document.getElementById("btnFilterAdd")?.addEventListener("click", showFilterPanel);
  document.getElementById("btnFilterClear")?.addEventListener("click", clearFilters);
}

function showFilterPanel() {
  const body = document.getElementById("filterPanelBody");
  let html = "";
  FILTERABLE_VARS.forEach(varName => {
    const label = varLabel(varName);
    const opts = getOptions(varName);
    if (!opts) return;
    html += `<div><strong style="font-size:13px">${varName} ${label}</strong>`;
    for (const [val, lbl] of Object.entries(opts)) {
      const checked = activeFilters[varName] && activeFilters[varName].includes(parseInt(val)) ? "checked" : "";
      html += `<div class="filter-option">
        <input type="checkbox" id="filt_${varName}_${val}" value="${val}" data-var="${varName}" ${checked}>
        <label for="filt_${varName}_${val}">${lbl}</label>
      </div>`;
    }
    html += `</div>`;
  });
  body.innerHTML = html;
  document.getElementById("filterPanel").classList.add("show");
}

function hideFilterPanel() {
  document.getElementById("filterPanel").classList.remove("show");
}

async function applyFilters() {
  const filters = {};
  document.querySelectorAll("#filterPanelBody input[type='checkbox']:checked").forEach(cb => {
    const varName = cb.dataset.var;
    const val = parseInt(cb.value);
    if (!filters[varName]) filters[varName] = [];
    filters[varName].push(val);
  });

  try {
    const result = await setFilters(filters);
    activeFilters = result.applied_filters || {};
    hideFilterPanel();
    updateFilterTags();
    await checkStatus();
    await refreshAllViews();
  } catch (err) {
    showToast(`❌ 筛选失败: ${err.message}`);
  }
}

async function clearFilters() {
  try {
    await clearFiltersApi();
    activeFilters = {};
    updateFilterTags();
    await checkStatus();
    await refreshAllViews();
  } catch (err) {
    console.error("清除筛选失败:", err);
  }
}

function removeFilter(varName) {
  if (activeFilters[varName]) {
    delete activeFilters[varName];
    applyFiltersWithCurrent();
  }
}

async function applyFiltersWithCurrent() {
  try {
    await setFilters(activeFilters);
    updateFilterTags();
    await checkStatus();
    await refreshAllViews();
  } catch (err) {
    console.error(err);
  }
}

function updateFilterTags() {
  const tagsDiv = document.getElementById("filterTags");
  const clearBtn = document.getElementById("btnFilterClear");
  const countEl = document.getElementById("filterCount");

  let html = "";
  let totalFilters = 0;
  for (const [varName, vals] of Object.entries(activeFilters)) {
    vals.forEach(val => {
      totalFilters++;
      const label = valueLabel(varName, val);
      html += `<span class="filter-tag">${varLabel(varName)}: ${label} <span class="remove" onclick="event.stopPropagation();removeFilter('${varName}')">✕</span></span>`;
    });
  }

  tagsDiv.innerHTML = html;
  clearBtn.style.display = totalFilters > 0 ? "" : "none";
  countEl.textContent = totalFilters > 0 ? `(${totalFilters}个筛选条件)` : "";
}

// ============================================================
// 全局刷新
// ============================================================
async function refreshAllViews() {
  disposeAllCharts();
  switch (currentTab) {
    case "overview": await loadOverview(); break;
    case "frequency": if (currentFreqVar) await selectFreqVar(currentFreqVar); break;
    case "stats": await loadStats(); break;
    case "crosstab": break;
    case "responses": await loadResponseList(1); break;
    case "export": await loadExportInfo(); break;
  }
}

// ============================================================
// Toast提示
// ============================================================
function showToast(message) {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "toast";
    toast.style.cssText = "position:fixed;top:20px;right:20px;background:#2c3e50;color:white;padding:12px 20px;border-radius:8px;font-size:14px;z-index:9999;transition:opacity 0.3s;opacity:1;box-shadow:0 4px 12px rgba(0,0,0,0.3)";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.style.opacity = "1";
  clearTimeout(toast._timeout);
  toast._timeout = setTimeout(() => { toast.style.opacity = "0"; }, 3000);
}
