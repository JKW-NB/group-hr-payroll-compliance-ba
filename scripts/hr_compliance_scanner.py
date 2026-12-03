"""
集团薪酬核算与招聘流程合规自动扫描脚本 (HR Compliance Scanner)
------------------------------------------------------------
输入：data/soe_payroll_ledger_50.csv & data/recruitment_funnel_18.csv
输出：outputs/薪酬与招聘合规异常扫描报告.md
"""
import os
import datetime
import pandas as pd

BASE_DIR = r"D:\Projects\国企经济分析\04_文旅人力薪酬与招聘合规台账"
PAY_PATH = os.path.join(BASE_DIR, "data", "soe_payroll_ledger_50.csv")
REC_PATH = os.path.join(BASE_DIR, "data", "recruitment_funnel_18.csv")
OUT_PATH = os.path.join(BASE_DIR, "outputs", "薪酬与招聘合规异常扫描报告.md")

def main():
    df_pay = pd.read_csv(PAY_PATH)
    df_rec = pd.read_csv(REC_PATH)

    pay_anom = []
    for _, r in df_pay.iterrows():
        flags = []
        if r["加班费"] > r["基本工资"] * 0.30:
            flags.append(f"加班费({r['加班费']}元)超基本工资30%红线")
        if r["社保公积金基数"] < r["基本工资"] * 0.85:
            flags.append(f"社保基数({r['社保公积金基数']}元)显著低于应发口径")
        if r["职级"] in ("L1", "L2") and r["基本工资"] > 18000:
            flags.append(f"{r['职级']}基本工资({r['基本工资']}元)触发职级薪酬倒挂预警")
        if flags:
            pay_anom.append({**r.to_dict(), "扫描结论": "；".join(flags)})

    rec_anom = []
    for _, r in df_rec.iterrows():
        flags = []
        if r["已招聘天数_TTF"] > 45:
            flags.append(f"招聘周期达 {r['已招聘天数_TTF']} 天（超 45 天红线）")
        if r["合规归档状态"] != "齐全":
            flags.append(f"合规缺件：{r['合规归档状态']}")
        if flags:
            rec_anom.append({**r.to_dict(), "扫描结论": "；".join(flags)})

    today = datetime.date.today().strftime("%Y-%m-%d")
    lines = [
        f"# 集团薪酬核算与招聘合规自动扫描报告（{today}）",
        "",
        f"> **薪酬核对范围**：50 名集团及项目端抽样员工，月度应发总额 **{df_pay['应发合计'].sum():,.0f} 元**，识别异常 **{len(pay_anom)} 人**。",
        f"> **招聘核查范围**：18 个在招岗位（计划编制 {df_rec['编制人数'].sum()} 人，已入职 {df_rec['实际入职'].sum()} 人），识别滞后/合规缺件岗位 **{len(rec_anom)} 个**。",
        "",
        "## 一、薪酬核算异常清单（发薪前强制复核项）",
        "",
        "| 员工编号 | 所属端 | 部门 | 职级 | 基本工资 | 加班费 | 社保基数 | 自动扫描异常说明 |",
        "| :--- | :--- | :--- | :---: | ---: | ---: | ---: | :--- |",
    ]
    for r in pay_anom:
        lines.append(f"| `{r['员工编号']}` | {r['所属端']} | {r['部门']} | {r['职级']} | {r['基本工资']:,} | {r['加班费']:,} | {r['社保公积金基数']:,} | {r['扫描结论']} |")

    lines.extend([
        "",
        "## 二、招聘滞后与合规缺件预警清单",
        "",
        "| 需求编号 | 所属端 | 需求部门 | 招聘岗位 | 已招天数(TTF) | 当前状态 | 自动扫描异常说明 |",
        "| :--- | :--- | :--- | :--- | ---: | :--- | :--- |",
    ])
    for r in rec_anom:
        lines.append(f"| `{r['需求编号']}` | {r['所属端']} | {r['需求部门']} | {r['招聘岗位']} | {r['已招聘天数_TTF']} 天 | {r['当前状态']} | {r['扫描结论']} |")

    lines.extend([
        "",
        "## 三、集团与项目端人事整改闭环建议",
        "1. **发薪前双人复核**：6 笔薪酬异常项须由项目端人事补交加班审批单、社保基数核定表或特批薪资定级说明，未经集团人力复核不得进入实发批次。",
        "2. **招聘合规门禁**：3 个缺少编制核准表/审批单/背调授权书的岗位，立即补齐归档材料后方可发放正式 Offer，确保国企招聘全流程可追溯。",
        "3. **高难度岗位破局**：对超过 45 天未到岗的紧缺技术/商务岗位（如夜游光影运维、文旅拓展经理），由集团人力统筹外部猎头或校企合作定向补池。",
    ])

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[HR AUDIT OK] PayrollAnom={len(pay_anom)}, RecAnom={len(rec_anom)} -> {OUT_PATH}")

if __name__ == "__main__":
    main()
