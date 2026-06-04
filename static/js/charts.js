/**
 * ECharts 图表构建器
 */

const CHART_COLORS = {
  primary: "#2E86C1",
  dark: "#1a5276",
  light: "#5DADE2",
  likert1: "#e53935",
  likert2: "#fb8c00",
  likert3: "#fdd835",
  likert4: "#81c784",
  likert5: "#43a047",
  pie: ["#2E86C1", "#5DADE2", "#3498DB", "#85C1E9", "#AED6F1", "#D4E6F1", "#E67E22", "#2ECC71", "#9B59B6", "#F39C12"],
  bar: ["#2E86C1", "#3498DB", "#5DADE2", "#85C1E9"],
};

// 所有图表实例（用于自适应resize）
const chartInstances = {};

function initChart(domId) {
  const dom = document.getElementById(domId);
  if (!dom) return null;
  // 销毁旧实例
  if (chartInstances[domId]) {
    chartInstances[domId].dispose();
  }
  const chart = echarts.init(dom);
  chartInstances[domId] = chart;
  return chart;
}

function resizeAllCharts() {
  Object.values(chartInstances).forEach(c => c.resize());
}
window.addEventListener("resize", resizeAllCharts);

/** 通用饼图 */
function renderPie(domId, data, title) {
  const chart = initChart(domId);
  if (!chart) return;
  chart.setOption({
    tooltip: { trigger: "item", formatter: "{b}: {c} ({d}%)" },
    legend: { orient: "vertical", right: 10, top: "center", textStyle: { fontSize: 12 } },
    series: [{
      name: title || "",
      type: "pie",
      radius: ["45%", "70%"],
      center: ["40%", "50%"],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 4, borderColor: "#fff", borderWidth: 2 },
      label: { show: true, formatter: "{b}\n{d}%" },
      emphasis: { label: { fontSize: 14, fontWeight: "bold" } },
      data: data.filter(d => d.value > 0),
      color: CHART_COLORS.pie,
    }],
  });
}

/** 横向柱状图 */
function renderHBar(domId, categories, values, title) {
  const chart = initChart(domId);
  if (!chart) return;
  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    grid: { left: "3%", right: "12%", bottom: "3%", containLabel: true },
    xAxis: { type: "value" },
    yAxis: { type: "category", data: categories, axisLabel: { fontSize: 11, width: 120, overflow: "truncate" } },
    series: [{
      type: "bar",
      data: values,
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
        { offset: 0, color: CHART_COLORS.dark },
        { offset: 1, color: CHART_COLORS.light },
      ]), borderRadius: [0, 4, 4, 0] },
      label: { show: true, position: "right", fontSize: 11 },
    }],
  });
}

/** 堆叠横向柱状图（Likert 5点） */
function renderStackedHBar(domId, categories, seriesData, title) {
  const chart = initChart(domId);
  if (!chart) return;
  const colors = [CHART_COLORS.likert1, CHART_COLORS.likert2, CHART_COLORS.likert3, CHART_COLORS.likert4, CHART_COLORS.likert5];
  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    legend: { top: 0, textStyle: { fontSize: 11 } },
    grid: { left: "3%", right: "8%", top: "30px", bottom: "3%", containLabel: true },
    xAxis: { type: "value", axisLabel: { formatter: "{value}%" } },
    yAxis: { type: "category", data: categories, axisLabel: { fontSize: 11, width: 150, overflow: "truncate" } },
    series: seriesData.map((s, i) => ({
      name: s.name,
      type: "bar",
      stack: "total",
      data: s.data,
      itemStyle: { color: colors[i] || CHART_COLORS.pie[i] },
      label: { show: false },
    })),
  });
}

/** 折线图 */
function renderLine(domId, xData, yData, title) {
  const chart = initChart(domId);
  if (!chart) return;
  chart.setOption({
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: xData, axisLabel: { rotate: 30, fontSize: 10 } },
    yAxis: { type: "value", minInterval: 1 },
    series: [{
      type: "line",
      data: yData,
      smooth: true,
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: "rgba(46,134,193,0.3)" },
        { offset: 1, color: "rgba(46,134,193,0.05)" },
      ])},
      lineStyle: { color: CHART_COLORS.primary, width: 2 },
      itemStyle: { color: CHART_COLORS.primary },
    }],
  });
}

/** 纵向柱状图 */
function renderVBar(domId, categories, values, title) {
  const chart = initChart(domId);
  if (!chart) return;
  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: categories, axisLabel: { rotate: 20, fontSize: 10 } },
    yAxis: { type: "value" },
    series: [{
      type: "bar",
      data: values,
      itemStyle: { color: CHART_COLORS.primary, borderRadius: [4, 4, 0, 0] },
      label: { show: true, position: "top", fontSize: 11 },
    }],
  });
}

/** 水平误差柱状图（Likert均值） */
function renderMeanBar(domId, items, means, stds) {
  const chart = initChart(domId);
  if (!chart) return;
  // 按均值排序
  const combined = items.map((item, i) => ({ item, mean: means[i], std: stds[i] }));
  combined.sort((a, b) => b.mean - a.mean);

  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" },
      formatter: params => {
        const p = params[0];
        const idx = p.dataIndex;
        return `${p.name}<br/>均值: ${combined[idx].mean}<br/>标准差: ${combined[idx].std}`;
      }
    },
    grid: { left: "3%", right: "8%", bottom: "3%", containLabel: true },
    xAxis: { type: "value", min: 1, max: 5, interval: 0.5 },
    yAxis: { type: "category", data: combined.map(c => truncate(c.item, 25)), axisLabel: { fontSize: 10 } },
    series: [{
      type: "bar",
      data: combined.map(c => c.mean),
      itemStyle: { color: CHART_COLORS.primary, borderRadius: [0, 4, 4, 0] },
      label: { show: true, position: "right", fontSize: 10, formatter: p => p.value.toFixed(2) },
      markLine: { silent: true, data: [{ xAxis: 3, label: { formatter: "中点3.0" }, lineStyle: { color: "#999", type: "dashed" } }] },
    }],
  });
}

/** 直方图 */
function renderHistogram(domId, data, title) {
  const chart = initChart(domId);
  if (!chart) return;
  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: data.map(d => d.range), axisLabel: { fontSize: 10 } },
    yAxis: { type: "value" },
    series: [{
      type: "bar",
      data: data.map(d => d.count),
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: CHART_COLORS.light },
        { offset: 1, color: CHART_COLORS.dark },
      ]), borderRadius: [6, 6, 0, 0] },
      label: { show: true, position: "top", fontSize: 12, fontWeight: "bold" },
    }],
  });
}

/** 频率图表自动选择类型 */
function renderFrequencyChart(domId, freqResult) {
  const { variable, label, type, frequencies } = freqResult;
  const dom = document.getElementById(domId);
  if (!dom || !frequencies || frequencies.length === 0) return;

  const nOpts = frequencies.length;
  const totalCount = frequencies.reduce((s, f) => s + f.count, 0);

  if (type === "checkbox") {
    // 多选：横向柱状图
    const cats = frequencies.map(f => f.label);
    const vals = frequencies.map(f => f.count);
    renderHBar(domId, cats, vals, label);
  } else if (type === "likert5" || type === "likert4") {
    // Likert：堆叠柱状图（百分比）
    const cats = [label];
    const maxN = type === "likert5" ? 5 : 4;
    const seriesData = [];
    for (let i = 1; i <= maxN; i++) {
      const f = frequencies.find(x => x.value === i);
      seriesData.push({
        name: f ? f.label : String(i),
        data: [f ? (f.count / totalCount * 100).toFixed(1) : 0],
      });
    }
    renderStackedHBar(domId, cats, seriesData, label);
  } else if (nOpts <= 6) {
    // 小选项数：饼图
    const data = frequencies.map(f => ({ name: f.label, value: f.count }));
    renderPie(domId, data, label);
  } else {
    // 多选项：横向柱状图
    const cats = frequencies.map(f => f.label);
    const vals = frequencies.map(f => f.count);
    renderHBar(domId, cats, vals, label);
  }
}

/** 交叉表柱状图 */
function renderCrosstabChart(domId, crosstabResult) {
  const chart = initChart(domId);
  if (!chart) return;

  const { table, row_label, col_label } = crosstabResult;
  // 提取唯一的行列值
  const rows = [...new Set(table.map(t => t.row))];
  const cols = [...new Set(table.map(t => t.col))];

  const seriesData = cols.map((col, ci) => {
    const data = rows.map(row => {
      const entry = table.find(t => t.row === row && t.col === col);
      return entry ? entry.count : 0;
    });
    return {
      name: col,
      type: "bar",
      data,
      itemStyle: { color: CHART_COLORS.pie[ci % CHART_COLORS.pie.length] },
      label: { show: true, position: "inside", fontSize: 10 },
    };
  });

  chart.setOption({
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    legend: { top: 0, textStyle: { fontSize: 11 } },
    grid: { left: "3%", right: "4%", top: "35px", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: rows },
    yAxis: { type: "value", name: "人数" },
    series: seriesData,
  });
}

/** 清空图表 */
function clearChart(domId) {
  const chart = initChart(domId);
  if (chart) chart.clear();
}

/** 销毁所有图表 */
function disposeAllCharts() {
  Object.keys(chartInstances).forEach(key => {
    chartInstances[key].dispose();
    delete chartInstances[key];
  });
}
