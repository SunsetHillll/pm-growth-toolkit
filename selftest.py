#!/usr/bin/env python3
"""一键自检四个模块是否可用（零依赖，离线运行）。

用法: python selftest.py
"""

from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path

from modules import generator, interview, obsidian_sync

ROOT = Path(__file__).resolve().parent


def check(name: str, cond: bool, detail: str = "") -> bool:
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return cond


def main() -> int:
    ok = True
    print("① 方案生成器")
    kb1 = generator.load_kb("methodology.json")
    kb2 = generator.load_kb("methodology_content.json")
    plan = generator.build_plan("送礼决策服务", "高焦虑送礼", "service", "中小企业HR,见家长个人", kb=kb1)
    score = generator.score_plan(plan, kb1)
    ok &= check("默认知识库生成完整方案", score["percent"] == 100, score["score"])
    ok &= check("B/C 端关键词归类", "B 端优先客户：** 中小企业HR" in plan and "C 端重点人群：** 见家长个人" in plan)
    plan2 = generator.build_plan("AI 工具教学社群", "职场 AI 效率提升", "content", kb=kb2)
    ok &= check("--kb 切换第二套知识库", "内容 IP" in plan2 and score["percent"] == 100)

    print("② 增长测算网页")
    html = (ROOT / "web" / "growth-calculator.html").read_text(encoding="utf-8")
    panels = len(re.findall(r'class="card"', html))
    ok &= check("五个测算面板齐全", panels == 5, f"{panels} 个")
    ok &= check("五类 render 函数齐全", all(f"render{n}" in html for n in ["UE", "Funnel", "ROI", "BE", "ICE"]))

    print("③ Obsidian 同步")
    with tempfile.TemporaryDirectory() as td:
        vault = Path(td) / "vault"
        (vault / "商业模式").mkdir(parents=True)
        (vault / "商业模式" / "测试笔记.md").write_text("# 测试\n内容", encoding="utf-8")
        out = Path(td) / "out"
        res = obsidian_sync.sync(str(vault), ["商业模式"], str(out))
        ok &= check("读取并加 frontmatter", res["copied"] == 1)
        ok &= check("生成作品集索引", (out / "README.md").exists() and "测试笔记" in (out / "README.md").read_text(encoding="utf-8"))

    print("④ 面试辅助")
    bank = interview.load_bank()
    ok &= check("题库分类与题量", len(bank["categories"]) >= 7, f"{len(bank['categories'])} 类 / {sum(len(v) for v in bank['categories'].values())} 题")
    ok &= check("抽题可用", bool(interview.pick_question("增长")))
    ok &= check("七步框架可用", "## 7." in interview.framework_guide("测试"))
    ok &= check("STAR 复盘可用", "## R · 结果" in interview.build_star("S", "T", "A", "R"))

    print("\n" + ("全部通过 ✓" if ok else "存在失败项 ✗"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
