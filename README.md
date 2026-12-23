<div align="center">

# PM / Growth Toolkit

**把产品与增长的方法论，固化成一个能实际运行的工具箱。**

> 不靠临场经验拍脑袋，靠可复用的框架 + 可执行的动作。

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/依赖-零第三方-brightgreen)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](#LICENSE)

</div>

---

## 为什么做这个

准备产品 / 增长负责人、Co-founder 机会时，我发现真正稀缺的不是「某个点子」，而是**一套稳定输出好方案的机制**：怎么定位、怎么排收入优先级、怎么冷启动、怎么设指标、怎么提前排雷。

于是把这套方法论从「靠个人经验」变成「可运行的工具」：输入场景，输出结构完整的方案；输入数据，实时算出增长健康度；输入笔记，自动同步成作品集；开练面试，有题库和拆解框架引导。

**这本身也是一个产品案例**：从用户痛点（面试准备靠经验、不稳定）→ 产品定位（方法论工具化）→ 最小可用版本（四个模块）→ 可验证指标（能否更快产出一份合格方案）。

## 四个小项目（点开即用）

| # | 小项目 | 解决什么 | 怎么用 |
|---|---|---|---|
| ① | [方案生成器](./projects/01-方案生成器.md) `generate` | 输入场景，自动生成定位/商业模式/冷启动/KPI/风险完整方案 + 结构自评 | 两套知识库可切换（`--kb`），无需 API key |
| ② | [增长测算网页](./projects/02-增长测算网页.md) `calc` | 实时算 LTV/CAC、AARRR 漏斗、冷启动 ROI、盈亏平衡、ICE 实验优先级 | 单页 HTML，浏览器打开即用 |
| ③ | [Obsidian 同步](./projects/03-Obsidian同步.md) `sync` | 按板块读取笔记 → 加 frontmatter → 生成作品集索引，默认只本地预览 | 默认本地预览，`--push` 才联网 |
| ④ | [面试辅助](./projects/04-面试辅助.md) `interview` | 7 类 26 题抽题、七步案例拆解框架、STAR 复盘、可选 AI 点评 | 离线可用，可选配 `OPENAI_API_KEY` |

每个小项目都有独立说明页（见 [`projects/`](./projects/README.md)）与真实示例输出（见 `examples/`），并可用 `python selftest.py` 一键自检。

## 快速开始

零第三方依赖，Python 3.9+ 直接跑：

```bash
git clone https://github.com/SunsetHillll/pm-growth-toolkit.git
cd pm-growth-toolkit

# ① 生成一份产品/增长方案（可切换知识库 + 结构自评）
python cli.py generate \
  --name "送礼决策服务" --scene "高焦虑送礼" --type service \
  --audience "中小企业HR/行政,销售商务团队,见家长/探病个人" \
  --score --output my-plan.md
# 切换到内容/出海方法论：加 --kb methodology_content.json

# 一键自检四个模块
python selftest.py

# ② 打开增长测算网页
python cli.py calc

# ③ 从 Obsidian 同步指定板块到作品集（默认仅本地预览）
python cli.py sync --vault "~/Documents/Obsidian Vault" --sections "商业模式" --out ./portfolio

# ④ 面试练习
python cli.py interview quiz --category 增长
python cli.py interview framework --topic "冷启动先 B 端还是 C 端"
python cli.py interview star --situation "..." --task "..." --action-text "..." --result "..."
```

## 方法论知识库

`kb/methodology.json` 与 `kb/interview_bank.json` 是这套工具的核心资产：

- **定位模板**：服务型 / SaaS 型 / 内容型，含「不做什么」清单
- **6 种收入模型** + 现金流优先级
- **产品形态矩阵** + **90 天冷启动** + **分层 KPI** + **风险库**
- **案例七步拆解法** + **STAR 模板** + **评分维度**

想换一套行业方法论？改 JSON 即可，无需改代码——这也是「把经验变成可配置资产」的设计意图。

## 目录结构

```
pm-growth-toolkit/
├── cli.py                       # 统一命令行入口
├── modules/
│   ├── generator.py             # ① 方案生成器
│   ├── obsidian_sync.py         # ③ Obsidian → 作品集同步
│   └── interview.py             # ④ 面试辅助 Agent
├── kb/
│   ├── methodology.json         # 产品/增长方法论知识库（服务型）
│   ├── methodology_content.json # 内容/出海方法论知识库（可切换）
│   └── interview_bank.json      # 面试题库（7 类 26 题）与拆解框架
├── web/
│   └── growth-calculator.html   # ② 增长测算单页工具（5 个面板）
├── projects/                    # 四个小项目的独立说明页（点开即用）
│   ├── README.md
│   ├── 01-方案生成器.md
│   ├── 02-增长测算网页.md
│   ├── 03-Obsidian同步.md
│   └── 04-面试辅助.md
├── examples/                    # 各模块真实示例输出
│   ├── gift-decision-sample.md
│   ├── content-community-sample.md
│   ├── sync-index-sample.md
│   ├── framework-sample.md
│   └── star-sample.md
├── docs/
│   ├── ARCHITECTURE.md          # 架构与设计说明
│   └── CALCULATOR_FORMULAS.md   # 测算公式与业务解读
├── selftest.py                  # 四模块一键自检
└── README.md
```

## 设计原则

1. **零依赖优先**：核心功能只用 Python 标准库 + 原生 HTML/JS，clone 下来就能跑。
2. **方法论与代码分离**：知识库是数据，改行业/换场景不改代码。
3. **默认安全**：同步工具默认只本地预览，`--push` 才联网；AI 点评需显式配置 key。
4. **输出即作品**：生成的方案、复盘、索引都能直接沉淀成求职材料。

## 关联作品集

- [送礼决策服务 · 商业模式与冷启动](https://github.com/SunsetHillll/gift-decision-growth-case)：本工具箱方法论的第一个完整实战案例。

---

MIT License · 作者：SunsetHillll
