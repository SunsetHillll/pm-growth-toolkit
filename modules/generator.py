"""PM / 增长方案生成器。

把方法论知识库 (kb/methodology.json) 与用户输入组合，自动生成一份
结构完整、可直接落地的产品/增长方案，无需任何外部 API key。

用法:
    python cli.py generate --name "送礼决策服务" --scene "高焦虑送礼" \
        --type service --audience "中小企业HR/行政,见家长/探病人群" \
        --output examples/my-plan.md
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

KB_PATH = Path(__file__).resolve().parent.parent / "kb" / "methodology.json"


KB_DIR = KB_PATH.parent


def load_kb(path: Path | str = KB_PATH) -> dict[str, Any]:
    """加载知识库；传文件名（如 methodology_content.json）时从 kb/ 目录解析。"""
    p = Path(path)
    if not p.is_absolute() and not p.exists():
        p = KB_DIR / p
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def score_plan(text: str, kb: dict[str, Any]) -> dict[str, Any]:
    """按方法论校验清单给生成方案做结构完整性自评（纯文本检查，不依赖 LLM）。"""
    checks = [
        ("一句话定位", "## 1. 一句话定位" in text and "**" in text),
        ("目标客户与场景", "## 2. 目标客户与场景" in text),
        ("产品形态矩阵", "## 3. 产品形态矩阵" in text and "|" in text),
        ("商业模式组合", "## 4. 商业模式组合" in text),
        ("冷启动计划", "## 5. 冷启动 90 天计划" in text),
        ("指标体系", "## 6. 核心 KPI" in text),
        ("风险与对策", "## 7. 风险与对策" in text),
        ("方法论校验清单", "## 8. 方法论校验清单" in text),
    ]
    passed = sum(1 for _, ok in checks if ok)
    return {
        "score": f"{passed}/{len(checks)}",
        "percent": round(passed / len(checks) * 100),
        "passed": [name for name, ok in checks if ok],
        "missing": [name for name, ok in checks if not ok],
        "principles": len(kb.get("principles", [])),
    }


def _bullets(items: list[str], indent: str = "- ") -> str:
    return "\n".join(f"{indent}{x}" for x in items)


def build_plan(
    name: str,
    scene: str,
    ptype: str = "service",
    audience: str = "",
    budget: str = "",
    kb: dict[str, Any] | None = None,
) -> str:
    """根据输入与知识库生成完整 Markdown 方案。"""
    kb = kb or load_kb()
    tpl = kb["positioning_templates"].get(ptype, kb["positioning_templates"]["service"])
    one_liner = tpl["one_liner"].format(scene=scene)
    audiences = [a.strip() for a in audience.split(",") if a.strip()] or ["B 端采购/负责人", "C 端高焦虑场景用户"]
    b_keywords = ("HR", "行政", "老板", "企业", "团队", "主办方", "采购", "银行", "保险", "B端", "B 端", "商务", "销售", "公司", "权益")
    c_keywords = ("家长", "探病", "个人", "朋友", "家庭", "C端", "C 端", "职场人士", "异地")
    b_aud, c_aud = [], []
    for a in audiences:
        if any(k in a for k in c_keywords):
            c_aud.append(a)
        elif any(k in a for k in b_keywords):
            b_aud.append(a)
        else:
            c_aud.append(a)
    if not b_aud:
        b_aud = ["B 端采购 / 负责人"]
    if not c_aud:
        c_aud = ["愿为确定性付费的个人用户"]

    # 收入优先级：服务型偏 B 端，内容型偏 CPS
    models = sorted(kb["revenue_models"], key=lambda m: m["priority"])
    if ptype == "content":
        models = sorted(models, key=lambda m: (0 if m["id"] == "cps" else 1, m["priority"]))

    lines: list[str] = []
    lines.append(f"# {name} · 产品与增长方案（自动生成）")
    lines.append("")
    lines.append(f"> 由 `pm-growth-toolkit` 基于内置方法论生成 · 类型：{tpl['label']}")
    lines.append("")
    lines.append("## 1. 一句话定位")
    lines.append("")
    lines.append(f"**{one_liner}**")
    lines.append("")
    lines.append("**升级原则 / 不做什么：**")
    lines.append("")
    lines.append(_bullets(tpl["donts"]))
    lines.append("")
    lines.append("## 2. 目标客户与场景")
    lines.append("")
    lines.append(f"- **核心场景：** {scene}")
    if budget:
        lines.append(f"- **预算 / 规模约束：** {budget}")
    lines.append("- **B 端优先客户：** " + "、".join(b_aud))
    lines.append("- **C 端重点人群：** " + "、".join(c_aud))
    lines.append("")
    lines.append("## 3. 产品形态矩阵（不靠独立 APP）")
    lines.append("")
    lines.append("| 形态 | 作用 | 优先级 |")
    lines.append("|---|---|---|")
    for p in kb["product_forms"]:
        lines.append(f"| {p['form']} | {p['role']} | {p['priority']} |")
    lines.append("")
    lines.append("## 4. 商业模式组合与收入优先级")
    lines.append("")
    lines.append("| # | 模式 | 类型 | 现金流 | 说明 |")
    lines.append("|---|---|---|---|---|")
    for i, m in enumerate(models, 1):
        lines.append(f"| {i} | {m['name']} | {m['type']} | {m['cashflow']} | {m['note']} |")
    lines.append("")
    lines.append("**早期原则：** " + kb["principles"][1] + "；" + kb["principles"][3])
    lines.append("")
    lines.append("## 5. 冷启动 90 天计划")
    lines.append("")
    for phase in kb["cold_start_90d"]:
        lines.append(f"### {phase['phase']}：{phase['goal']}")
        lines.append("")
        lines.append(_bullets(phase["actions"]))
        lines.append("")
    lines.append("## 6. 核心 KPI")
    lines.append("")
    lines.append("| 维度 | 指标 |")
    lines.append("|---|---|")
    for dim, metrics in kb["kpi_framework"].items():
        lines.append(f"| {dim} | {'、'.join(metrics)} |")
    lines.append("")
    lines.append("## 7. 风险与对策")
    lines.append("")
    lines.append("| 风险 | 对策 |")
    lines.append("|---|---|")
    for r in kb["risk_library"]:
        lines.append(f"| {r['risk']} | {r['counter']} |")
    lines.append("")
    lines.append("## 8. 方法论校验清单")
    lines.append("")
    for i, p in enumerate(kb["principles"], 1):
        lines.append(f"{i}. [ ] {p}")
    lines.append("")
    lines.append("---")
    lines.append("*生成结果应结合真实用户访谈与试点数据迭代，方法论是起点不是终点。*")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(build_plan("示例产品", "高焦虑决策场景"))
