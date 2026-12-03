import os
import json
import sys

SHARED_CSS = '\n    :root {\n      --bg: #f8fafc; --surface: #ffffff; --surface-muted: #f1f5f9; --border: #e2e8f0;\n      --text: #0f172a; --text-secondary: #475569; --text-muted: #64748b;\n      --primary: #2563eb; --primary-soft: #eff6ff; --teal: #0d9488; --teal-soft: #f0fdfa;\n      --amber: #d97706; --amber-soft: #fffbeb; --danger: #dc2626; --danger-soft: #fef2f2;\n      --radius: 12px; --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);\n    }\n    * { box-sizing: border-box; margin: 0; padding: 0; }\n    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; -webkit-font-smoothing: antialiased; }\n    .app-shell { display: flex; min-height: 100vh; }\n    .sidebar { width: 252px; background: #0f172a; color: #e2e8f0; padding: 24px 16px; display: flex; flex-direction: column; flex-shrink: 0; position: sticky; top: 0; height: 100vh; }\n    .brand { padding: 0 8px 20px; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 20px; }\n    .brand-tag { display: inline-block; font-size: 11px; font-weight: 600; letter-spacing: 0.04em; padding: 2px 8px; border-radius: 999px; margin-bottom: 8px; }\n    .brand h1 { font-size: 16px; font-weight: 700; color: #ffffff; line-height: 1.35; }\n    .brand p { font-size: 12px; color: #94a3b8; margin-top: 4px; }\n    .nav-list { display: flex; flex-direction: column; gap: 6px; flex: 1; }\n    .nav-btn { display: flex; align-items: center; gap: 10px; width: 100%; text-align: left; padding: 11px 12px; border: none; border-radius: 8px; background: transparent; color: #cbd5e1; font-size: 13.5px; font-weight: 500; cursor: pointer; transition: all 0.15s ease; }\n    .nav-btn:hover { background: rgba(255,255,255,0.07); color: #ffffff; }\n    .nav-btn.active { background: var(--primary); color: #ffffff; font-weight: 600; }\n    .nav-step { width: 20px; height: 20px; border-radius: 6px; background: rgba(255,255,255,0.12); display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; }\n    .nav-btn.active .nav-step { background: rgba(255,255,255,0.24); }\n    .sidebar-foot { border-top: 1px solid rgba(255,255,255,0.08); padding-top: 14px; font-size: 11.5px; color: #94a3b8; line-height: 1.65; }\n    .sidebar-foot strong { color: #e2e8f0; display: block; margin-bottom: 4px; }\n    .main { flex: 1; padding: 24px 32px 48px; max-width: 1440px; width: 100%; overflow-x: hidden; }\n    .topbar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 22px; }\n    .page-title h2 { font-size: 22px; font-weight: 700; color: var(--text); letter-spacing: -0.01em; }\n    .page-title p { font-size: 13.5px; color: var(--text-muted); margin-top: 4px; }\n    .filter-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }\n    .filter-label { font-size: 12.5px; font-weight: 600; color: var(--text-secondary); }\n    .pill-group { display: flex; flex-wrap: wrap; gap: 6px; }\n    .pill-btn { padding: 6px 12px; border-radius: 999px; border: 1px solid var(--border); background: var(--surface); color: var(--text-secondary); font-size: 12.5px; font-weight: 500; cursor: pointer; transition: all 0.15s ease; }\n    .pill-btn:hover { border-color: var(--primary); color: var(--primary); }\n    .pill-btn.active { background: var(--primary); border-color: var(--primary); color: #ffffff; }\n    .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px; }\n    .kpi-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px 20px; box-shadow: var(--shadow); }\n    .kpi-label { font-size: 12.5px; font-weight: 600; color: var(--text-muted); display: flex; justify-content: space-between; align-items: center; }\n    .kpi-value { font-size: 25px; font-weight: 700; color: var(--text); margin-top: 8px; font-variant-numeric: tabular-nums; letter-spacing: -0.02em; }\n    .kpi-sub { margin-top: 8px; font-size: 12px; color: var(--text-secondary); display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }\n    .badge { display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 999px; font-size: 11.5px; font-weight: 600; }\n    .badge-danger { background: var(--danger-soft); color: var(--danger); }\n    .badge-teal { background: var(--teal-soft); color: var(--teal); }\n    .badge-amber { background: var(--amber-soft); color: var(--amber); }\n    .badge-blue { background: var(--primary-soft); color: var(--primary); }\n    .grid-2-eq { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-bottom: 20px; }\n    .sim-grid { display: grid; grid-template-columns: 1fr 1.25fr; gap: 20px; margin-bottom: 20px; }\n    .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; box-shadow: var(--shadow); margin-bottom: 20px; }\n    .grid-2-eq .card, .sim-grid .card { margin-bottom: 0; }\n    .card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 14px; }\n    .card-title { font-size: 15px; font-weight: 700; color: var(--text); }\n    .card-desc { font-size: 12.5px; color: var(--text-muted); margin-top: 2px; }\n    .chart-box { width: 100%; height: 320px; }\n    .callout { background: var(--amber-soft); border: 1px solid #fde68a; border-left: 4px solid var(--amber); border-radius: 10px; padding: 14px 18px; margin-bottom: 18px; font-size: 13.5px; color: #78350f; }\n    .table-wrap { overflow-x: auto; max-height: 460px; overflow-y: auto; }\n    table { width: 100%; border-collapse: collapse; font-size: 13px; font-variant-numeric: tabular-nums; }\n    th { text-align: right; padding: 10px 12px; background: var(--surface-muted); color: var(--text-secondary); font-weight: 600; font-size: 12px; border-bottom: 1px solid var(--border); white-space: nowrap; position: sticky; top: 0; }\n    th:first-child, td:first-child { text-align: left; }\n    td { text-align: right; padding: 10px 12px; border-bottom: 1px solid #f1f5f9; white-space: nowrap; }\n    tr:hover { background: #f8fafc; }\n    .slider-group { margin-bottom: 16px; }\n    .slider-head { display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 6px; }\n    .slider-val { color: var(--primary); font-variant-numeric: tabular-nums; }\n    input[type="range"] { width: 100%; accent-color: var(--primary); cursor: pointer; }\n    .status-box { border-radius: 10px; padding: 16px 18px; margin-top: 12px; border: 1px solid var(--border); }\n    .status-go { background: var(--teal-soft); border-color: #99f6e4; color: #115e59; }\n    .status-warn { background: var(--amber-soft); border-color: #fde68a; color: #92400e; }\n    .status-nogo { background: var(--danger-soft); border-color: #fecaca; color: #991b1b; }\n    .status-title { font-size: 15px; font-weight: 700; margin-bottom: 4px; }\n    .status-body { font-size: 13px; line-height: 1.55; }\n    .btn-action { padding: 4px 10px; border-radius: 6px; border: 1px solid var(--border); font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.15s ease; }\n    .btn-teal { background: var(--teal-soft); color: var(--teal); border-color: #99f6e4; }\n    .btn-teal:hover { background: #ccfbf1; }\n    .btn-blue { background: var(--primary); color: #fff; border-color: var(--primary); padding: 7px 14px; font-size: 12.5px; }\n    .btn-blue:hover { background: #1d4ed8; }\n    .btn-outline { background: var(--surface); color: var(--text-secondary); border-color: var(--border); padding: 7px 14px; font-size: 12.5px; }\n    .btn-outline:hover { border-color: var(--primary); color: var(--primary); }\n    .report-pre { background: #f8fafc; border: 1px solid var(--border); border-radius: 10px; padding: 16px; font-family: Consolas, "Microsoft YaHei", monospace; font-size: 12.5px; white-space: pre-wrap; line-height: 1.65; color: #1e293b; max-height: 390px; overflow-y: auto; }\n    .view-section { display: none; }\n    .view-section.active { display: block; }\n    @media (max-width: 1024px) {\n      .app-shell { flex-direction: column; }\n      .sidebar { width: 100%; height: auto; position: static; padding: 16px; }\n      .nav-list { flex-direction: row; flex-wrap: wrap; }\n      .nav-btn { width: auto; flex: 1; min-width: 140px; }\n      .sidebar-foot { display: none; }\n      .main { padding: 18px 16px 36px; }\n      .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }\n      .grid-2-eq, .sim-grid { grid-template-columns: 1fr; }\n    }\n'

BASE_DIR = r"D:\Projects\国企经济分析\04_文旅人力薪酬与招聘合规台账"
with open(os.path.join(BASE_DIR, "data", "hr_dashboard_payload.json"), "r", encoding="utf-8") as f:
    DATA = json.load(f)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>文旅集团薪酬核算、招聘漏斗与人效合规看板 — HR Operations BA</title>
  <script src="https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"></script>
  <style>{SHARED_CSS}</style>
</head>
<body>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <span class="brand-tag" style="color:#a78bfa;background:rgba(167,139,250,0.16);">GROUP HR &amp; PAYROLL</span>
        <h1>文旅人力合规诊断</h1>
        <p>薪酬核算 · 招聘漏斗 · 人效留才</p>
      </div>
      <nav class="nav-list">
        <button class="nav-btn active" data-view="attrition"><span class="nav-step">1</span> 集团人效与离职归因</button>
        <button class="nav-btn" data-view="compliance"><span class="nav-step">2</span> 薪酬校验与招聘漏斗</button>
        <button class="nav-btn" data-view="simulator"><span class="nav-step">3</span> 调薪降离职成本模拟</button>
      </nav>
      <div class="sidebar-foot">
        <strong>严谨口径说明</strong>
        人效底稿：IBM HR 1,470 条真实数据<br/>
        薪酬校验：50 名抽样台账 3 类红线<br/>
        招聘跟踪：集团+项目端 18 个在招岗<br/>
        口径：超45天/缺审批单自动触发预警
      </div>
    </aside>

    <main class="main">
      <!-- VIEW 1 -->
      <section id="view-attrition" class="view-section active">
        <div class="topbar">
          <div class="page-title">
            <h2>集团人效结构、职级薪资带与离职风险归因（IBM HR 真实数据）</h2>
            <p>基于 1,470 条公开员工记录，量化识别“高加班 + 低薪酬”叠加带来的核心岗位流失风险</p>
          </div>
        </div>

        <div class="kpi-grid" id="hr-ov-kpis"></div>

        <div class="grid-2-eq">
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">9 大核心岗位：离职率(%) vs 加班占比(%) 风险对比</div>
                <div class="card-desc">一线销售代表离职率高达 39.8%、初级技术与 HR 岗超 23%，且加班群体离职率达非加班群体 2.92 倍</div>
              </div>
              <span class="badge badge-danger">1,470 人实证</span>
            </div>
            <div id="chart-hr-roles" class="chart-box"></div>
          </div>
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">L1–L5 职级薪资带宽（P25 / P50 / P75）与离职率曲线</div>
                <div class="card-desc">L1 基层岗位中位月薪最低且离职率高达 26.3%，呈典型“基层高频流动、中高层稳态”结构</div>
              </div>
              <span class="badge badge-teal">薪资结构锚点</span>
            </div>
            <div id="chart-hr-levels" class="chart-box"></div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">各业务部门人效、薪酬中位数与离职率汇总明细</div>
              <div class="card-desc">用于向集团管理层汇报各部门人力健康度，并制定差异化招聘补员与留才策略</div>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>业务部门</th><th>在册人数</th><th>离职人数</th><th>离职率(%)</th>
                  <th>加班占比(%)</th><th>平均月薪($)</th><th>中位月薪($)</th><th>平均年调薪幅度</th>
                </tr>
              </thead>
              <tbody id="hr-dept-tbody"></tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- VIEW 2 -->
      <section id="view-compliance" class="view-section">
        <div class="topbar">
          <div class="page-title">
            <h2>集团及项目端薪酬核算合规校验 &amp; 招聘全流程漏斗</h2>
            <p>打通“集团职能端 + 园博文旅项目端”双端人事台账，发薪前自动拦阻异常项，招聘全流程留痕防滞后</p>
          </div>
          <div class="filter-bar">
            <span class="filter-label">归属端筛选：</span>
            <div class="pill-group" id="hr-unit-pills">
              <button class="pill-btn active" data-unit="ALL">全集团合并</button>
              <button class="pill-btn" data-unit="集团职能端">集团职能端</button>
              <button class="pill-btn" data-unit="文旅项目端">文旅项目端</button>
            </div>
          </div>
        </div>

        <div class="callout" id="hr-comp-callout"></div>

        <div class="grid-2-eq">
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">招聘全流程转化漏斗（投递 → 初筛 → 一面 → 终面 → Offer → 入职）</div>
                <div class="card-desc">直观监控各环节转化率，定位“简历池不足”与“Offer 拒签/薪资谈判滞后”卡点</div>
              </div>
              <span class="badge badge-blue" id="hr-unit-badge">全集团合并</span>
            </div>
            <div id="chart-hr-funnel" class="chart-box"></div>
          </div>
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">在招岗位招聘周期（TTF 天数）分布与 45 天红线监控</div>
                <div class="card-desc">超过 45 天红线或缺少编制/审批/背调资料的岗位自动标红挂牌督办</div>
              </div>
              <span class="badge badge-danger">红线 45 天</span>
            </div>
            <div id="chart-hr-ttf" class="chart-box"></div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">薪酬核算异常待复核明细表（发薪前强制阻断清单）</div>
              <div class="card-desc">自动核查“加班费超基本工资 30% / 社保基数偏离应发口径 / L1-L2 职级薪酬倒挂”三类合规红线</div>
            </div>
            <span class="badge badge-danger" id="hr-pay-anom-badge">-</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>员工编号</th><th>所属端</th><th>部门</th><th>职级</th><th>基本工资(元)</th>
                  <th>加班费(元)</th><th>应发合计(元)</th><th>社保基数(元)</th><th>实发工资(元)</th><th>自动校验异常说明</th>
                </tr>
              </thead>
              <tbody id="hr-pay-tbody"></tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- VIEW 3 -->
      <section id="view-simulator" class="view-section">
        <div class="topbar">
          <div class="page-title">
            <h2>精准留才与人工成本盈亏平衡模拟器（降加班 + 关键岗调薪）</h2>
            <p>量化测算“压降加班率 + 基层高危岗定向调薪”与“节省替代招聘及培训成本”之间的财务平衡点</p>
          </div>
        </div>

        <div class="kpi-grid" id="hr-sim-kpis"></div>

        <div class="sim-grid">
          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">留才与人工成本预算参数调节</div>
                <div class="card-desc">基准：高危基层/一线岗位共 450 人、当前年离职率 26%、平均月薪 1.0 万元</div>
              </div>
            </div>
            <div class="slider-group">
              <div class="slider-head"><span>高危岗位预期年离职率压降幅度（pct）</span><span class="slider-val" id="v-drop">8.0 pct</span></div>
              <input type="range" id="s-drop" min="2" max="15" step="1" value="8" />
            </div>
            <div class="slider-group">
              <div class="slider-head"><span>定向留才调薪幅度（占高危岗位薪资池 %）</span><span class="slider-val" id="v-raise">4.0%</span></div>
              <input type="range" id="s-raise" min="0" max="10" step="0.5" value="4.0" />
            </div>
            <div class="slider-group">
              <div class="slider-head"><span>单人替代招聘+培训+磨合综合成本（万元/人）</span><span class="slider-val" id="v-rep">6.0 万</span></div>
              <input type="range" id="s-rep" min="2" max="12" step="0.5" value="6.0" />
            </div>
            <div id="hr-sim-status" class="status-box status-go"></div>
          </div>

          <div class="card">
            <div class="card-head">
              <div>
                <div class="card-title">成本效益敏感性：离职率压降幅度 vs 年度人工成本净节约（万元）</div>
                <div class="card-desc">在 2% / 4% / 7% 三档调薪幅度下，评估不同离职率改善效果的财务回本线</div>
              </div>
            </div>
            <div id="chart-hr-sens" class="chart-box"></div>
          </div>
        </div>
      </section>
    </main>
  </div>

  <script>
    const DATA = {json.dumps(DATA, ensure_ascii=False)};
    let currentUnit = "ALL";
    const charts = {{}};
    function getChart(id) {{ if (!charts[id]) charts[id] = echarts.init(document.getElementById(id)); return charts[id]; }}

    document.querySelectorAll(".nav-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const view = btn.dataset.view;
        document.querySelectorAll(".nav-btn").forEach(b => b.classList.toggle("active", b === btn));
        document.querySelectorAll(".view-section").forEach(s => s.classList.toggle("active", s.id === "view-" + view));
        setTimeout(() => {{
          if (view === "attrition") renderAttrition();
          if (view === "compliance") renderCompliance();
          if (view === "simulator") renderHrSim();
          Object.values(charts).forEach(c => c.resize());
        }}, 30);
      }});
    }});

    function renderAttrition() {{
      const o = DATA.overall;
      document.getElementById("hr-ov-kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-label"><span>在册分析总样本</span><span>IBM HR 公开</span></div><div class="kpi-value">${{o.total_emp.toLocaleString()}} 人</div><div class="kpi-sub"><span>离职 ${{o.attrition_cnt}} 人 · 3 大核心部门</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>整体年离职率</span><span>基准水平</span></div><div class="kpi-value" style="color:var(--amber)">${{o.attrition_rate_pct}}%</div><div class="kpi-sub"><span>平均年调薪 ${{o.avg_hike_pct}}%</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>加班群体离职率</span><span>核心归因</span></div><div class="kpi-value" style="color:var(--danger)">${{o.ot_yes_attrition_pct}}%</div><div class="kpi-sub"><span class="badge badge-danger">非加班仅 ${{o.ot_no_attrition_pct}}%</span><span>高出 2.92 倍</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>全员月薪中位数</span><span>薪酬锚点</span></div><div class="kpi-value">$${{o.median_monthly_income.toLocaleString()}}</div><div class="kpi-sub"><span>均值 $${{o.avg_monthly_income.toLocaleString()}} (右偏结构)</span></div></div>
      `;

      const roles = DATA.roles;
      getChart("chart-hr-roles").setOption({{
        tooltip: {{ trigger: "axis" }},
        legend: {{ top: 0, left: "center" }},
        grid: {{ left: 48, right: 20, top: 44, bottom: 72 }},
        xAxis: {{ type: "category", data: roles.map(r => r.JobRole), axisLabel: {{ interval: 0, rotate: 28, fontSize: 10.5 }} }},
        yAxis: {{ type: "value", axisLabel: {{ formatter: "{{value}}%" }}, splitLine: {{ lineStyle: {{ type: "dashed", color: "#e2e8f0" }} }} }},
        series: [
          {{ name: "离职率(%)", type: "bar", barMaxWidth: 20, data: roles.map(r => ({{ value: r.attrition_rate_pct, itemStyle: {{ color: r.attrition_rate_pct >= 20 ? "#dc2626" : "#2563eb", borderRadius: [4,4,0,0] }} }})), label: {{ show: true, position: "top", formatter: "{{c}}%", fontSize: 10 }} }},
          {{ name: "加班占比(%)", type: "line", data: roles.map(r => r.overtime_rate_pct), itemStyle: {{ color: "#d97706" }}, lineStyle: {{ width: 2.2 }} }}
        ]
      }});

      const lvls = DATA.levels;
      getChart("chart-hr-levels").setOption({{
        tooltip: {{ trigger: "axis" }},
        legend: {{ top: 0, left: "center" }},
        grid: {{ left: 56, right: 48, top: 44, bottom: 34 }},
        xAxis: {{ type: "category", data: lvls.map(l => "L" + l.JobLevel) }},
        yAxis: [
          {{ type: "value", name: "月薪($)", splitLine: {{ lineStyle: {{ type: "dashed", color: "#e2e8f0" }} }} }},
          {{ type: "value", name: "离职率%", max: 35, splitLine: {{ show: false }} }}
        ],
        series: [
          {{ name: "P25月薪", type: "bar", barMaxWidth: 18, data: lvls.map(l => l.p25_income), itemStyle: {{ color: "#cbd5e1", borderRadius: [3,3,0,0] }} }},
          {{ name: "P50中位月薪", type: "bar", barMaxWidth: 18, data: lvls.map(l => l.p50_income), itemStyle: {{ color: "#0d9488", borderRadius: [3,3,0,0] }} }},
          {{ name: "P75月薪", type: "bar", barMaxWidth: 18, data: lvls.map(l => l.p75_income), itemStyle: {{ color: "#2563eb", borderRadius: [3,3,0,0] }} }},
          {{ name: "职级离职率(%)", type: "line", yAxisIndex: 1, data: lvls.map(l => l.attrition_rate_pct), itemStyle: {{ color: "#dc2626" }}, lineStyle: {{ width: 2.6 }}, label: {{ show: true, formatter: "{{c}}%" }} }}
        ]
      }});

      document.getElementById("hr-dept-tbody").innerHTML = DATA.depts.map(d => `
        <tr>
          <td style="font-weight:700;">${{d.dept_cn}}</td>
          <td>${{d.headcount}}</td>
          <td>${{d.attrition_cnt}}</td>
          <td><span class="badge ${{d.attrition_rate_pct >= 19 ? 'badge-danger' : 'badge-teal'}}">${{d.attrition_rate_pct}}%</span></td>
          <td>${{d.overtime_rate_pct}}%</td>
          <td>$${{d.avg_income.toLocaleString()}}</td>
          <td>$${{d.median_income.toLocaleString()}}</td>
          <td>${{d.avg_hike_pct}}%</td>
        </tr>
      `).join("");
    }}

    document.querySelectorAll("#hr-unit-pills .pill-btn").forEach(btn => btn.addEventListener("click", () => {{
      currentUnit = btn.dataset.unit;
      document.querySelectorAll("#hr-unit-pills .pill-btn").forEach(b => b.classList.toggle("active", b === btn));
      renderCompliance();
    }}));

    function renderCompliance() {{
      const pList = currentUnit === "ALL" ? DATA.payroll : DATA.payroll.filter(x => x["所属端"] === currentUnit);
      const rList = currentUnit === "ALL" ? DATA.recruitment : DATA.recruitment.filter(x => x["所属端"] === currentUnit);
      const pAnom = pList.filter(x => x["合规核对异常"] !== "正常");
      const rWarn = rList.filter(x => x["已招聘天数_TTF"] > 45 || x["合规归档状态"] !== "齐全");

      document.getElementById("hr-unit-badge").textContent = currentUnit === "ALL" ? "全集团合并" : currentUnit;
      document.getElementById("hr-pay-anom-badge").textContent = `拦截异常 ${{pAnom.length}} / ${{pList.length}} 人`;
      document.getElementById("hr-comp-callout").innerHTML =
        `<strong>集团与项目端人事合规扫描结论（${{currentUnit === 'ALL' ? '全集团合并' : currentUnit}}）：</strong>薪酬侧核对 <strong>${{pList.length}} 人</strong>（应发总额 <strong>${{(pList.reduce((s,x)=>s+x['应发合计'],0)/1e4).toFixed(1)}} 万元</strong>），拦截发薪前高危异常 <strong>${{pAnom.length}} 笔</strong>；招聘侧跟踪 <strong>${{rList.length}} 个</strong>在招岗位（计划编制 ${{rList.reduce((s,x)=>s+x['编制人数'],0)}} 人、已入职 ${{rList.reduce((s,x)=>s+x['实际入职'],0)}} 人），发现 <strong>${{rWarn.length}} 个</strong>超 45 天滞后或合规缺件岗位。`;

      const stages = ["简历投递", "简历初筛", "一面人数", "终面人数", "发放Offer", "实际入职"];
      const fVals = stages.map(st => rList.reduce((s, r) => s + r[st], 0));
      getChart("chart-hr-funnel").setOption({{
        tooltip: {{ trigger: "item", formatter: "{{b}}: {{c}} 人" }},
        series: [{{
          type: "funnel", left: "10%", top: 18, bottom: 18, width: "80%",
          sort: "descending", gap: 4,
          label: {{ show: true, position: "inside", formatter: "{{b}}: {{c}}人", color: "#fff", fontWeight: 600 }},
          data: stages.map((st, i) => ({{
            name: st, value: fVals[i],
            itemStyle: {{ color: ["#1e3a8a","#2563eb","#3b82f6","#0ea5a4","#0d9488","#059669"][i] }}
          }}))
        }}]
      }});

      const sortedRec = [...rList].sort((a, b) => b["已招聘天数_TTF"] - a["已招聘天数_TTF"]).slice(0, 10);
      getChart("chart-hr-ttf").setOption({{
        tooltip: {{ trigger: "axis" }},
        grid: {{ left: 130, right: 28, top: 20, bottom: 30 }},
        xAxis: {{ type: "value", name: "天数", splitLine: {{ lineStyle: {{ type: "dashed", color: "#e2e8f0" }} }} }},
        yAxis: {{ type: "category", data: sortedRec.map(r => r["招聘岗位"]).reverse(), axisLabel: {{ fontSize: 11 }} }},
        series: [{{
          type: "bar", barMaxWidth: 18,
          data: sortedRec.map(r => ({{
            value: r["已招聘天数_TTF"],
            itemStyle: {{ color: (r["已招聘天数_TTF"] > 45 || r["合规归档状态"] !== "齐全") ? "#dc2626" : "#2563eb", borderRadius: [0,4,4,0] }}
          }})).reverse(),
          label: {{ show: true, position: "right", formatter: "{{c}}天" }},
          markLine: {{ data: [{{ xAxis: 45, name: "45天红线", lineStyle: {{ color: "#dc2626", type: "dashed" }} }}] }}
        }}]
      }});

      document.getElementById("hr-pay-tbody").innerHTML = pAnom.map(r => `
        <tr style="background:#fff7f7;">
          <td style="font-weight:700;">${{r["员工编号"]}}</td>
          <td>${{r["所属端"]}}</td>
          <td style="text-align:left;">${{r["部门"]}}</td>
          <td><span class="badge badge-blue">${{r["职级"]}}</span></td>
          <td>${{r["基本工资"].toLocaleString()}}</td>
          <td style="font-weight:700;color:${{r['加班费']>r['基本工资']*0.3?'var(--danger)':'inherit'}}">${{r["加班费"].toLocaleString()}}</td>
          <td>${{r["应发合计"].toLocaleString()}}</td>
          <td style="font-weight:700;color:${{r['社保公积金基数']<r['基本工资']*0.85?'var(--danger)':'inherit'}}">${{r["社保公积金基数"].toLocaleString()}}</td>
          <td>${{r["实发工资"].toLocaleString()}}</td>
          <td style="text-align:left;"><span class="badge badge-danger">${{r["合规核对异常"]}}</span></td>
        </tr>
      `).join("") || `<tr><td colspan="10" style="text-align:center;color:var(--teal);padding:20px;">当前筛选端无薪酬异常记录</td></tr>`;
    }}

    ["s-drop", "s-raise", "s-rep"].forEach(id => document.getElementById(id).addEventListener("input", renderHrSim));

    function renderHrSim() {{
      const dropPct = parseFloat(document.getElementById("s-drop").value);
      const raisePct = parseFloat(document.getElementById("s-raise").value);
      const repCost = parseFloat(document.getElementById("s-rep").value);
      document.getElementById("v-drop").textContent = dropPct.toFixed(1) + " pct";
      document.getElementById("v-raise").textContent = raisePct.toFixed(1) + "%";
      document.getElementById("v-rep").textContent = repCost.toFixed(1) + " 万";

      // Base: 450 high-risk frontline/junior employees, avg annual salary 12w RMB (total payroll pool = 5,400w RMB)
      const savedHeads = Math.round(450 * (dropPct / 100.0));
      const savedCost = savedHeads * repCost; // in 万元
      const raiseCost = 450 * 12.0 * (raisePct / 100.0); // in 万元
      const netSave = savedCost - raiseCost;
      const roi = raiseCost > 0 ? (savedCost / raiseCost) : 9.9;

      document.getElementById("hr-sim-kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-label"><span>年度减少核心流失</span><span>450人高危池</span></div><div class="kpi-value">${{savedHeads}} 人</div><div class="kpi-sub"><span>离职率压降 -${{dropPct}} pct</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>节省替代招聘与磨合成本</span><span>降本收益</span></div><div class="kpi-value" style="color:var(--teal)">+${{savedCost.toFixed(0)}} 万</div><div class="kpi-sub"><span>按 ${{repCost.toFixed(1)}} 万/人测算</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>定向调薪年度增支</span><span>预算投入</span></div><div class="kpi-value">${{raiseCost.toFixed(0)}} 万</div><div class="kpi-sub"><span>定向调薪 ${{raisePct.toFixed(1)}}%</span></div></div>
        <div class="kpi-card"><div class="kpi-label"><span>年度人工成本净节约</span><span>收益 - 增支</span></div><div class="kpi-value" style="color:${{netSave >= 0 ? 'var(--teal)' : 'var(--danger)'}}">${{netSave >= 0 ? '+' : ''}}${{netSave.toFixed(0)}} 万</div><div class="kpi-sub"><span class="badge ${{netSave >= 0 ? 'badge-teal' : 'badge-danger'}}">投入产出比 ${{roi.toFixed(2)}}×</span></div></div>
      `;

      const box = document.getElementById("hr-sim-status");
      if (netSave >= 20) {{
        box.className = "status-box status-go";
        box.innerHTML = `<div class="status-title">GO：精准留才方案财务净收益为正（年净节约 +${{netSave.toFixed(0)}} 万元，ROI ${{roi.toFixed(2)}}×）</div><div class="status-body">通过“压降无效加班 + 定向调薪 ${{raisePct.toFixed(1)}}%”减少 ${{savedHeads}} 名一线熟练员工流失，节省的招聘培训成本远超薪资增支，建议向集团汇报立项。</div>`;
      }} else if (netSave >= 0) {{
        box.className = "status-box status-warn";
        box.innerHTML = `<div class="status-title">CAUTION：财务基本打平（净节约 +${{netSave.toFixed(0)}} 万元），建议优先用非现金排班优化降离职</div><div class="status-body">当前调薪增支接近节省的替代成本，建议将普调改为“绩效达标与满年留任奖金”，提高预算精准度。</div>`;
      }} else {{
        box.className = "status-box status-nogo";
        box.innerHTML = `<div class="status-title">NO-GO：调薪增支超出替代成本节约（净增支 ${{Math.abs(netSave).toFixed(0)}} 万元）</div><div class="status-body">单靠普调 ${{raisePct.toFixed(1)}}% 性价比偏低，建议先通过优化景区/酒店排班压降加班率（IBM 实证显示压降加班可使离职率降近 2/3）。</div>`;
      }}

      const drops = [2, 4, 6, 8, 10, 12, 14];
      getChart("chart-hr-sens").setOption({{
        tooltip: {{ trigger: "axis" }},
        legend: {{ top: 0, left: "center" }},
        grid: {{ left: 52, right: 24, top: 44, bottom: 40 }},
        xAxis: {{ type: "category", name: "离职率压降(pct)", nameLocation: "middle", nameGap: 26, data: drops.map(d => "-" + d + " pct") }},
        yAxis: {{ type: "value", name: "年净节约(万元)", splitLine: {{ lineStyle: {{ type: "dashed", color: "#e2e8f0" }} }} }},
        series: [
          {{ name: "调薪 2%", type: "line", data: drops.map(d => +(Math.round(450*d/100)*repCost - 5400*0.02).toFixed(0)), itemStyle: {{ color: "#0d9488" }} }},
          {{ name: `当前调薪(${{raisePct}}%)`, type: "line", data: drops.map(d => +(Math.round(450*d/100)*repCost - 5400*raisePct/100).toFixed(0)), itemStyle: {{ color: "#2563eb" }}, lineStyle: {{ width: 3 }} }},
          {{ name: "调薪 7%", type: "line", data: drops.map(d => +(Math.round(450*d/100)*repCost - 5400*0.07).toFixed(0)), itemStyle: {{ color: "#d97706" }}, lineStyle: {{ type: "dashed" }} }},
          {{ name: "盈亏平衡线(0万)", type: "line", data: drops.map(() => 0), itemStyle: {{ color: "#dc2626" }}, lineStyle: {{ width: 2, type: "dotted" }}, symbol: "none" }}
        ]
      }});
    }}

    renderAttrition();
    window.addEventListener("resize", () => Object.values(charts).forEach(c => c.resize()));
  </script>
</body>
</html>"""

out_path = os.path.join(BASE_DIR, "outputs", "hr_compensation_recruitment_dashboard.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print("[P4 DASHBOARD OK]", out_path)
