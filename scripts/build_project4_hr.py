import os
import json
import numpy as np
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = r"D:\Projects\国企经济分析\04_文旅人力薪酬与招聘合规台账"
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Load & Analyze Real IBM HR Analytics Dataset (1,470 rows)
raw_path = os.path.join(DATA_DIR, "WA_Fn-UseC_-HR-Employee-Attrition.csv")
df = pd.read_csv(raw_path)
df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
df["OverTimeFlag"] = (df["OverTime"] == "Yes").astype(int)

# Overall KPIs
overall = {
    "total_emp": int(len(df)),
    "attrition_cnt": int(df["AttritionFlag"].sum()),
    "attrition_rate_pct": round(df["AttritionFlag"].mean() * 100, 2),
    "overtime_rate_pct": round(df["OverTimeFlag"].mean() * 100, 2),
    "ot_yes_attrition_pct": round(df.loc[df["OverTime"] == "Yes", "AttritionFlag"].mean() * 100, 2),
    "ot_no_attrition_pct": round(df.loc[df["OverTime"] == "No", "AttritionFlag"].mean() * 100, 2),
    "avg_monthly_income": round(df["MonthlyIncome"].mean(), 0),
    "median_monthly_income": round(df["MonthlyIncome"].median(), 0),
    "avg_hike_pct": round(df["PercentSalaryHike"].mean(), 2),
}
print("=== Real IBM HR Overview ===", overall)

# Department summary
dept_map_cn = {
    "Research & Development": "研发与产品部 (R&D)",
    "Sales": "市场与销售部 (Sales)",
    "Human Resources": "人力资源部 (HR)",
}
dept_agg = df.groupby("Department").agg(
    headcount=("EmployeeNumber", "count"),
    attrition_cnt=("AttritionFlag", "sum"),
    attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100, 2)),
    overtime_rate_pct=("OverTimeFlag", lambda s: round(s.mean() * 100, 2)),
    avg_income=("MonthlyIncome", lambda s: round(s.mean(), 0)),
    median_income=("MonthlyIncome", lambda s: round(s.median(), 0)),
    avg_hike_pct=("PercentSalaryHike", lambda s: round(s.mean(), 2)),
).reset_index()
dept_agg["dept_cn"] = dept_agg["Department"].map(dept_map_cn)

# Role summary (Top risk roles)
role_agg = df.groupby("JobRole").agg(
    headcount=("EmployeeNumber", "count"),
    attrition_cnt=("AttritionFlag", "sum"),
    attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100, 2)),
    overtime_rate_pct=("OverTimeFlag", lambda s: round(s.mean() * 100, 2)),
    avg_income=("MonthlyIncome", lambda s: round(s.mean(), 0)),
).reset_index().sort_values("attrition_rate_pct", ascending=False)

# JobLevel salary bands (P25, P50, P75, Mean, Attrition)
lvl_agg = df.groupby("JobLevel").agg(
    headcount=("EmployeeNumber", "count"),
    p25_income=("MonthlyIncome", lambda s: round(s.quantile(0.25), 0)),
    p50_income=("MonthlyIncome", lambda s: round(s.median(), 0)),
    p75_income=("MonthlyIncome", lambda s: round(s.quantile(0.75), 0)),
    avg_income=("MonthlyIncome", lambda s: round(s.mean(), 0)),
    attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100, 2)),
).reset_index()

print("\n=== Top 5 Attrition JobRoles ===")
print(role_agg.head(5).to_string(index=False))

# 2. Build 50-Employee SOE Payroll Reconciliation Ledger (Sampled from real IBM records, scaled to Beijing RMB monthly bands)
rng = np.random.default_rng(2026)
sample50 = df[df["Attrition"] == "No"].sample(50, random_state=42).reset_index(drop=True)
unit_map = {
    "Human Resources": ("集团职能端", "人力资源部"),
    "Research & Development": ("文旅项目端", "景区与演艺运营部"),
    "Sales": ("文旅项目端", "酒店与商业营销部"),
}
payroll_rows = []
for idx, r in sample50.iterrows():
    unit, dept_cn = unit_map[r["Department"]]
    lvl = int(r["JobLevel"])
    # Scale IBM MonthlyIncome (~2000-19000 USD) into realistic Beijing SOE monthly RMB bands (7,000 - 32,000 RMB)
    base_pay = int(round(min(26000, max(6000, r["MonthlyIncome"] * 1.45)), -2))
    allowance = int(lvl * 800)
    perf_bonus = int(round(base_pay * (0.20 if r["PerformanceRating"] == 4 else 0.12), -1))
    ot_pay = int(round(base_pay * rng.uniform(0.08, 0.22), -1)) if r["OverTime"] == "Yes" else 0
    ss_base = base_pay + allowance

    # Inject realistic payroll audit anomalies (6 clear audit cases out of 50)
    note = "正常"
    if idx in (4, 21):
        ot_pay = int(round(base_pay * 0.38, -1))   # Overtime > 30% of base pay!
        note = "加班费超基本工资30%红线"
    elif idx in (11, 33):
        ss_base = int(round(base_pay * 0.65, -2))  # Social security base under-declared!
        note = "社保缴费基数偏离应发口径"
    elif idx in (18, 42):
        lvl = 2
        base_pay = 19800                           # Level 2 earning more than Level 4 median -> pay inversion!
        note = "职级薪酬倒挂(超职级P90)"

    gross = base_pay + allowance + perf_bonus + ot_pay
    ss_emp = round(ss_base * 0.225, 2)  # Beijing employee social security + housing fund (~22.5%)
    taxable = max(0.0, gross - ss_emp - 5000.0)
    tax = round(taxable * 0.10 - 210, 2) if taxable > 3000 else round(taxable * 0.03, 2)
    tax = max(0.0, tax)
    net_pay = round(gross - ss_emp - tax, 2)

    payroll_rows.append({
        "员工编号": f"WL-{int(r['EmployeeNumber']):04d}",
        "所属端": unit,
        "部门": dept_cn,
        "岗位": r["JobRole"],
        "职级": f"L{lvl}",
        "职级数值": lvl,
        "基本工资": base_pay,
        "岗位津贴": allowance,
        "绩效奖金": perf_bonus,
        "加班费": ot_pay,
        "应发合计": gross,
        "社保公积金基数": ss_base,
        "个人五险一金": ss_emp,
        "预扣个税": tax,
        "实发工资": net_pay,
        "合规核对异常": note,
    })

df_pay = pd.DataFrame(payroll_rows)
df_pay.to_csv(os.path.join(DATA_DIR, "soe_payroll_ledger_50.csv"), index=False, encoding="utf-8-sig")

# 3. Build 18-Requisition Group & Project-Site Recruitment Funnel Ledger
req_specs = [
    ("REQ-2026-01", "集团职能端", "人力资源部", "人力专员(薪酬/招聘)", 1, 142, 38, 14, 4, 1, 1, 28, "已完成", "齐全"),
    ("REQ-2026-02", "集团职能端", "商业运营部", "企业管理专员", 2, 168, 46, 18, 6, 2, 1, 34, "入职审批中", "齐全"),
    ("REQ-2026-03", "集团职能端", "财务管理部", "预算与税务会计", 1, 95, 24, 9, 3, 1, 1, 31, "已完成", "齐全"),
    ("REQ-2026-04", "集团职能端", "法务合规部", "合规风控专员", 1, 88, 22, 8, 3, 1, 0, 48, "Offer待接受", "齐全"),
    ("REQ-2026-05", "集团职能端", "战略投资部", "文旅项目拓展经理", 1, 64, 15, 6, 2, 0, 0, 56, "终面推进中", "缺用人部门审批单"),
    ("REQ-2026-06", "集团职能端", "党群综合部", "综合文字秘书", 1, 112, 30, 10, 3, 1, 1, 25, "已完成", "齐全"),
    ("REQ-2026-07", "文旅项目端", "园博大酒店", "前厅运营主管", 2, 126, 40, 18, 6, 3, 2, 22, "已完成", "齐全"),
    ("REQ-2026-08", "文旅项目端", "园博大酒店", "餐饮宴会销售经理", 2, 104, 32, 14, 5, 2, 1, 39, "背调中", "齐全"),
    ("REQ-2026-09", "文旅项目端", "园博大酒店", "工程机电维保主管", 1, 52, 14, 5, 2, 1, 0, 54, "Offer拒签重招", "齐全"),
    ("REQ-2026-10", "文旅项目端", "景区运营部", "文旅活动策划专员", 3, 215, 62, 24, 9, 4, 3, 27, "已完成", "齐全"),
    ("REQ-2026-11", "文旅项目端", "景区运营部", "票务与游客服务中心主管", 2, 134, 38, 15, 5, 2, 2, 24, "已完成", "齐全"),
    ("REQ-2026-12", "文旅项目端", "景区运营部", "夜游光影技术运维工程师", 2, 48, 11, 4, 2, 0, 0, 62, "简历池不足", "齐全"),
    ("REQ-2026-13", "文旅项目端", "商业营销部", "新媒体运营(抖音/小红书)", 2, 196, 54, 20, 7, 3, 2, 21, "已完成", "齐全"),
    ("REQ-2026-14", "文旅项目端", "商业营销部", "研学渠道大客户经理", 2, 76, 19, 7, 2, 1, 0, 51, "薪资谈判滞后", "缺编制核准表"),
    ("REQ-2026-15", "文旅项目端", "安全保障部", "景区安全应急专员", 2, 92, 28, 12, 4, 2, 2, 29, "已完成", "齐全"),
    ("REQ-2026-16", "文旅项目端", "物业设施部", "商业物业客服专员", 3, 154, 48, 22, 8, 4, 3, 19, "已完成", "齐全"),
    ("REQ-2026-17", "集团职能端", "数智信息部", "数据分析与信息化专员", 1, 130, 34, 12, 4, 1, 1, 32, "已完成", "齐全"),
    ("REQ-2026-18", "文旅项目端", "园博大酒店", "财务审计与收银主管", 1, 84, 21, 8, 3, 1, 0, 47, "背调异常复核", "缺背调授权书"),
]
df_rec = pd.DataFrame(req_specs, columns=[
    "需求编号", "所属端", "需求部门", "招聘岗位", "编制人数",
    "简历投递", "简历初筛", "一面人数", "终面人数", "发放Offer", "实际入职",
    "已招聘天数_TTF", "当前状态", "合规归档状态"
])
df_rec.to_csv(os.path.join(DATA_DIR, "recruitment_funnel_18.csv"), index=False, encoding="utf-8-sig")

# 4. Build Formatted 4-Sheet Excel Workbook with Live Formulas
wb = openpyxl.Workbook()
NAVY_FILL = PatternFill("solid", fgColor="1B365D")
SUB_FILL = PatternFill("solid", fgColor="D9E1F2")
RED_FILL = PatternFill("solid", fgColor="FEE2E2")
AMBER_FILL = PatternFill("solid", fgColor="FEF3C7")
GREEN_FILL = PatternFill("solid", fgColor="DCFCE7")
WHITE_BOLD = Font(name="Microsoft YaHei", size=10, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Microsoft YaHei", size=14, bold=True, color="1B365D")
BODY_FONT = Font(name="Microsoft YaHei", size=10, color="1F2937")
BOLD_FONT = Font(name="Microsoft YaHei", size=10, bold=True, color="1F2937")
NOTE_FONT = Font(name="Microsoft YaHei", size=9, italic=True, color="6B7280")
THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"), right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"), bottom=Side(style="thin", color="D1D5DB"),
)

def style_hdr(ws, r, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row=r, column=c)
        cell.fill = NAVY_FILL
        cell.font = WHITE_BOLD
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.row_dimensions[r].height = 28

def auto_w(ws, min_w=11, max_w=32):
    for col in ws.columns:
        cl = get_column_letter(col[0].column)
        mx = 0
        for cell in col:
            val = str(cell.value or "")
            w = 12 if val.startswith("=") else sum(2 if ord(ch) > 127 else 1 for ch in val)
            if w > mx:
                mx = w
        ws.column_dimensions[cl].width = max(min_w, min(max_w, mx + 3))

# Sheet 1: 部门人效与离职分析 (Real IBM HR 1,470 rows)
ws1 = wb.active
ws1.title = "部门人效与离职(IBM真实)"
ws1["A1"] = "企业部门人效、薪酬水平与离职风险分析表（基于 IBM HR Analytics 1,470 条真实公开数据）"
ws1["A1"].font = TITLE_FONT
ws1["A2"] = f"大盘基线：总人数 {overall['total_emp']} 人｜总离职率 {overall['attrition_rate_pct']}%｜加班员工离职率 {overall['ot_yes_attrition_pct']}% vs 非加班 {overall['ot_no_attrition_pct']}%（高出 2.9 倍）"
ws1["A2"].font = NOTE_FONT
h1 = ["部门名称", "在册人数", "离职人数", "离职率(%)", "加班员工占比(%)", "平均月薪($)", "中位月薪($)", "平均年调薪幅度(%)"]
ws1.append([])
ws1.append(h1)
style_hdr(ws1, 4, len(h1))
for idx, r in dept_agg.iterrows():
    rn = 5 + idx
    vals = [r["dept_cn"], int(r["headcount"]), int(r["attrition_cnt"]), f"=ROUND(C{rn}/B{rn}*100, 2)",
            r["overtime_rate_pct"], r["avg_income"], r["median_income"], r["avg_hike_pct"]]
    for ci, v in enumerate(vals, 1):
        c = ws1.cell(row=rn, column=ci, value=v)
        c.font = BODY_FONT
        c.border = THIN_BORDER
        c.alignment = Alignment(horizontal="left" if ci == 1 else "right", vertical="center")
        if ci in (6, 7):
            c.number_format = "#,##0"
ws1.cell(row=8, column=1, value="全公司合计/均值").font = BOLD_FONT
ws1.cell(row=8, column=2, value="=SUM(B5:B7)").font = BOLD_FONT
ws1.cell(row=8, column=3, value="=SUM(C5:C7)").font = BOLD_FONT
ws1.cell(row=8, column=4, value="=ROUND(C8/B8*100, 2)").font = BOLD_FONT
ws1.cell(row=8, column=5, value=overall["overtime_rate_pct"]).font = BOLD_FONT
ws1.cell(row=8, column=6, value=overall["avg_monthly_income"]).font = BOLD_FONT
ws1.cell(row=8, column=7, value=overall["median_monthly_income"]).font = BOLD_FONT
ws1.cell(row=8, column=8, value=overall["avg_hike_pct"]).font = BOLD_FONT
for ci in range(1, 9):
    ws1.cell(row=8, column=ci).fill = SUB_FILL
    ws1.cell(row=8, column=ci).border = THIN_BORDER
auto_w(ws1)

# Sheet 2: 薪酬核算与合规校验台账 (50 Employees with Live Formulas)
ws2 = wb.create_sheet("薪酬核算与合规校验台账")
ws2["A1"] = "文旅集团及项目端月度薪酬核算与合规自动校验台账（50名抽样员工样本）"
ws2["A1"].font = TITLE_FONT
ws2["A2"] = "规则：加班费 > 基本工资30% 或 社保基数 < 基本工资85% 或 L1-L2基本工资 > 18,000元 -> 自动标红【高风险-核查】。"
ws2["A2"].font = NOTE_FONT
h2 = ["员工编号", "所属端", "部门", "岗位", "职级", "基本工资", "岗位津贴", "绩效奖金", "加班费",
      "应发合计", "社保公积金基数", "个人五险一金(22.5%)", "预扣个税", "实发工资", "自动合规状态"]
ws2.append([])
ws2.append(h2)
style_hdr(ws2, 4, len(h2))
for idx, r in df_pay.iterrows():
    rn = 5 + idx
    vals = [
        r["员工编号"], r["所属端"], r["部门"], r["岗位"], r["职级"],
        r["基本工资"], r["岗位津贴"], r["绩效奖金"], r["加班费"],
        f"=SUM(F{rn}:I{rn})",
        r["社保公积金基数"],
        f"=ROUND(K{rn}*0.225, 2)",
        r["预扣个税"],
        f"=ROUND(J{rn}-L{rn}-M{rn}, 2)",
        f'=IF(OR(I{rn}>F{rn}*0.3, K{rn}<F{rn}*0.85, AND(OR(E{rn}="L1",E{rn}="L2"), F{rn}>18000)), "异常-需复核", "合规通过")'
    ]
    for ci, v in enumerate(vals, 1):
        c = ws2.cell(row=rn, column=ci, value=v)
        c.font = BODY_FONT
        c.border = THIN_BORDER
        c.alignment = Alignment(horizontal="center" if ci in (1, 2, 5, 15) else ("left" if ci in (3, 4) else "right"), vertical="center")
        if ci in (6, 7, 8, 9, 10, 11, 12, 13, 14):
            c.number_format = "#,##0.00"
    st_cell = ws2.cell(row=rn, column=15)
    st_cell.fill = RED_FILL if r["合规核对异常"] != "正常" else GREEN_FILL
auto_w(ws2)

# Sheet 3: 招聘漏斗与进度台账 (18 Requisitions with Live Formulas)
ws3 = wb.create_sheet("集团及项目端招聘漏斗台账")
ws3["A1"] = "文旅集团及项目端招聘流程落地与进度跟踪台账（18个在招岗位）"
ws3["A1"].font = TITLE_FONT
ws3["A2"] = "规则：招聘周期 > 45天 或 合规归档资料缺失 -> 【红色滞后/合规预警】；30–45天 -> 【黄色重点跟进】；已完结且齐全 -> 【绿色正常】。"
ws3["A2"].font = NOTE_FONT
h3 = ["需求编号", "所属端", "需求部门", "招聘岗位", "编制数", "简历投递", "初筛通过", "一面", "终面",
      "发Offer", "实际入职", "初筛转化率(%)", "Offer接受率(%)", "已招聘天数", "合规归档状态", "流程预警状态"]
ws3.append([])
ws3.append(h3)
style_hdr(ws3, 4, len(h3))
for idx, r in df_rec.iterrows():
    rn = 5 + idx
    vals = [
        r["需求编号"], r["所属端"], r["需求部门"], r["招聘岗位"], r["编制人数"],
        r["简历投递"], r["简历初筛"], r["一面人数"], r["终面人数"], r["发放Offer"], r["实际入职"],
        f"=ROUND(G{rn}/F{rn}*100, 1)",
        f'=IF(J{rn}>0, ROUND(K{rn}/J{rn}*100, 1), 0)',
        r["已招聘天数_TTF"], r["合规归档状态"],
        f'=IF(OR(N{rn}>45, O{rn}<>"齐全"), "高风险-滞后/缺件", IF(K{rn}<E{rn}, "跟进中", "正常闭环"))'
    ]
    for ci, v in enumerate(vals, 1):
        c = ws3.cell(row=rn, column=ci, value=v)
        c.font = BODY_FONT
        c.border = THIN_BORDER
        c.alignment = Alignment(horizontal="center" if ci in (1, 2, 15, 16) else ("left" if ci in (3, 4) else "right"), vertical="center")
    st_cell = ws3.cell(row=rn, column=16)
    if r["已招聘天数_TTF"] > 45 or r["合规归档状态"] != "齐全":
        st_cell.fill = RED_FILL
    elif r["实际入职"] < r["编制人数"]:
        st_cell.fill = AMBER_FILL
    else:
        st_cell.fill = GREEN_FILL
auto_w(ws3)

# Sheet 4: 人事合规风控汇总
ws4 = wb.create_sheet("人事合规风控汇总")
ws4["A1"] = "薪酬核算与招聘合规风控汇总表（动态公式联动）"
ws4["A1"].font = TITLE_FONT
ws4.append([])
ws4.append(["风控监控模块", "监控指标项", "统计结果", "管理动作与合规要求"])
style_hdr(ws4, 3, 4)
summary_rows = [
    ("薪酬核算校验", "异常待复核人数 (人)", "=COUNTIF('薪酬核算与合规校验台账'!$O$5:$O$54, \"异常-需复核\")", "发薪日前3个工作日完成薪酬异动说明签批，严禁未经核准发放"),
    ("薪酬核算校验", "合规通过人数 (人)", "=COUNTIF('薪酬核算与合规校验台账'!$O$5:$O$54, \"合规通过\")", "按集团标准流程提交财务复核并归档电子工资台账"),
    ("薪酬核算校验", "抽样月度应发总额 (元)", "=SUM('薪酬核算与合规校验台账'!$J$5:$J$54)", "与月度人工成本预算核对偏差，偏差>5%须书面说明"),
    ("招聘流程落地", "滞后/缺件高风险岗位 (个)", "=COUNTIF('集团及项目端招聘漏斗台账'!$P$5:$P$22, \"高风险-滞后/缺件\")", "超45天岗位启动定向寻访/渠道复盘；缺失审批单/背调书暂停发Offer"),
    ("招聘流程落地", "累计发放 Offer 总数 (份)", "=SUM('集团及项目端招聘漏斗台账'!$J$5:$J$22)", "跟踪录用审批与入职体检、背调完整度"),
    ("招聘流程落地", "累计实际入职人数 (人)", "=SUM('集团及项目端招聘漏斗台账'!$K$5:$K$22)", "建立入职首月融入回访机制，降低试用期流失"),
]
for idx, (m, k, fml, adv) in enumerate(summary_rows):
    rn = 4 + idx
    ws4.cell(row=rn, column=1, value=m).font = BOLD_FONT
    ws4.cell(row=rn, column=2, value=k).font = BODY_FONT
    ws4.cell(row=rn, column=3, value=fml).font = BOLD_FONT
    ws4.cell(row=rn, column=3).alignment = Alignment(horizontal="right")
    ws4.cell(row=rn, column=3).number_format = "#,##0"
    ws4.cell(row=rn, column=4, value=adv).font = BODY_FONT
    for ci in range(1, 5):
        ws4.cell(row=rn, column=ci).border = THIN_BORDER
auto_w(ws4, min_w=16, max_w=56)

excel_path = os.path.join(OUT_DIR, "文旅集团薪酬核算与招聘合规台账.xlsx")
wb.save(excel_path)
print("Saved Excel:", excel_path)

# 5. Save Dashboard JSON Payload
payload = {
    "overall": overall,
    "depts": dept_agg.to_dict(orient="records"),
    "roles": role_agg.to_dict(orient="records"),
    "levels": lvl_agg.to_dict(orient="records"),
    "payroll": df_pay.to_dict(orient="records"),
    "recruitment": df_rec.to_dict(orient="records"),
}
with open(os.path.join(DATA_DIR, "hr_dashboard_payload.json"), "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("Saved HR dashboard JSON payload.")
