#!/usr/bin/env python3
"""pm-growth-toolkit 统一命令行入口。

零第三方依赖，Python 3.9+ 直接运行。

示例:
    python cli.py generate --name "送礼决策服务" --scene "高焦虑送礼" --type service
    python cli.py calc            # 打开增长测算网页
    python cli.py sync --vault "~/Documents/Obsidian Vault" --sections "商业模式"
    python cli.py interview quiz --category 增长
    python cli.py interview framework --topic "冷启动先 B 端还是 C 端"
    python cli.py interview star --situation "..." --task "..." --action "..." --result "..."
"""

from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

from modules import generator, interview, obsidian_sync

ROOT = Path(__file__).resolve().parent


def cmd_generate(a: argparse.Namespace) -> None:
    kb = generator.load_kb(a.kb) if a.kb else None
    text = generator.build_plan(
        name=a.name, scene=a.scene, ptype=a.type, audience=a.audience, budget=a.budget, kb=kb
    )
    if a.output:
        out = Path(a.output).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"已生成方案：{out}")
    else:
        print(text)
    if a.score:
        import json
        report = generator.score_plan(text, kb or generator.load_kb())
        print("\n[方案质量自评] " + json.dumps(report, ensure_ascii=False))


def cmd_calc(a: argparse.Namespace) -> None:
    page = ROOT / "web" / "growth-calculator.html"
    print(f"增长测算工具：{page}")
    if not a.no_open:
        webbrowser.open(page.as_uri())


def cmd_sync(a: argparse.Namespace) -> None:
    sections = [s.strip() for s in a.sections.split(",") if s.strip()]
    res = obsidian_sync.sync(
        vault=a.vault, sections=sections, out=a.out, push=a.push, repo=a.repo
    )
    print(json_pretty(res))


def cmd_interview(a: argparse.Namespace) -> None:
    if a.action == "quiz":
        if a.list:
            for q in interview.list_questions(a.category):
                print(" -", q)
        else:
            print("题目：", interview.pick_question(a.category))
    elif a.action == "framework":
        print(interview.framework_guide(a.topic or ""))
    elif a.action == "star":
        print(interview.build_star(a.situation, a.task, a.action_text, a.result))
    elif a.action == "review":
        print(interview.ai_review(a.question or "", a.answer or ""))


def json_pretty(obj: dict) -> str:
    import json
    return json.dumps(obj, ensure_ascii=False, indent=2)


def main() -> None:
    p = argparse.ArgumentParser(prog="pm-growth-toolkit", description="PM / 增长方法论工具箱")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="生成产品/增长方案")
    g.add_argument("--name", required=True, help="产品/项目名")
    g.add_argument("--scene", required=True, help="核心场景")
    g.add_argument("--type", default="service", choices=["service", "saas", "content"], help="产品类型")
    g.add_argument("--audience", default="", help="目标人群，逗号分隔")
    g.add_argument("--budget", default="", help="预算/规模约束")
    g.add_argument("--kb", default="", help="知识库文件名（如 methodology_content.json），默认 methodology.json")
    g.add_argument("--score", action="store_true", help="输出方案结构完整性自评")
    g.add_argument("--output", default="", help="输出 Markdown 文件路径")
    g.set_defaults(func=cmd_generate)

    c = sub.add_parser("calc", help="打开增长测算网页")
    c.add_argument("--no-open", action="store_true", help="只打印路径不自动打开")
    c.set_defaults(func=cmd_calc)

    s = sub.add_parser("sync", help="Obsidian → 作品集同步")
    s.add_argument("--vault", required=True, help="Obsidian vault 路径")
    s.add_argument("--sections", required=True, help="板块名，逗号分隔")
    s.add_argument("--out", default="./portfolio_out", help="输出目录")
    s.add_argument("--push", action="store_true", help="推送到 GitHub（默认仅本地预览）")
    s.add_argument("--repo", default="", help="--push 时的 git 远端地址")
    s.set_defaults(func=cmd_sync)

    iv = sub.add_parser("interview", help="面试辅助 Agent")
    iv.add_argument("action", choices=["quiz", "framework", "star", "review"])
    iv.add_argument("--category", default="", help="题目分类")
    iv.add_argument("--list", action="store_true", help="列出该分类全部题目")
    iv.add_argument("--topic", default="", help="案例题目")
    iv.add_argument("--situation", default="")
    iv.add_argument("--task", default="")
    iv.add_argument("--action-text", dest="action_text", default="")
    iv.add_argument("--result", default="")
    iv.add_argument("--question", default="")
    iv.add_argument("--answer", default="")
    iv.set_defaults(func=cmd_interview)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
