"""面试辅助 Agent（离线可用，可选接入 LLM）。

三个能力：
1. 抽题 / 按类别练习（random / list）
2. 案例拆解框架引导（framework）：根据题库的七步法生成回答提纲
3. STAR 复盘生成器（star）：把一段经历填进 STAR 结构并输出自评清单

可选 LLM 增强：设置环境变量 OPENAI_API_KEY（及可选 OPENAI_BASE_URL / OPENAI_MODEL）
后，--ai 会调用兼容 OpenAI 的接口做点评；未设置则完全离线运行。
"""

from __future__ import annotations

import json
import os
import random
import urllib.request
from pathlib import Path

BANK_PATH = Path(__file__).resolve().parent.parent / "kb" / "interview_bank.json"


def load_bank(path: Path = BANK_PATH) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def list_questions(category: str = "", bank: dict | None = None) -> list[str]:
    bank = bank or load_bank()
    cats = bank["categories"]
    if category:
        return cats.get(category, [])
    return [q for qs in cats.values() for q in qs]


def pick_question(category: str = "", bank: dict | None = None) -> str:
    pool = list_questions(category, bank)
    if not pool:
        return "（该分类暂无题目）"
    return random.choice(pool)


def framework_guide(topic: str = "", bank: dict | None = None) -> str:
    bank = bank or load_bank()
    fw = bank["case_framework"]
    lines = [f"# {fw['name']}" + (f" · 题目：{topic}" if topic else ""), ""]
    for s in fw["steps"]:
        lines.append(f"## {s['step']}. {s['name']}")
        lines.append("")
        lines.append(s["prompt"])
        lines.append("")
    lines.append("## 自评清单（回答完逐条打勾）")
    lines.append("")
    for r in bank["scoring_rubric"]:
        lines.append(f"- [ ] {r}")
    return "\n".join(lines) + "\n"


def build_star(situation: str, task: str, action: str, result: str, bank: dict | None = None) -> str:
    bank = bank or load_bank()
    tpl = bank["star_template"]
    lines = ["# STAR 复盘", ""]
    for key, label in [("S", "情境"), ("T", "任务"), ("A", "行动"), ("R", "结果")]:
        val = {"S": situation, "T": task, "A": action, "R": result}[key]
        lines.append(f"## {key} · {label}")
        lines.append("")
        lines.append(f"_{tpl[key]}_")
        lines.append("")
        lines.append(val.strip() or "（待补充）")
        lines.append("")
    lines.append("## 面试官可能追问")
    lines.append("")
    lines.append("- 如果重来一次，你会改哪个决策？")
    lines.append("- 这个结果里，哪部分是你 personally 贡献的？")
    lines.append("- 能沉淀成可复用的方法吗？")
    return "\n".join(lines) + "\n"


def ai_review(question: str, answer: str) -> str:
    """可选：调用兼容 OpenAI 的接口做点评。无 key 时返回提示。"""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return "未设置 OPENAI_API_KEY，已跳过 AI 点评（其余功能离线可用）。"
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": "你是资深产品经理/增长负责人，按结构化维度点评面试回答，给出具体改进建议，简洁。"},
            {"role": "user", "content": f"题目：{question}\n\n回答：{answer}"},
        ],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


if __name__ == "__main__":
    print("随机题目：", pick_question("增长"))
    print(framework_guide("冷启动先 B 端还是 C 端")[:400])
